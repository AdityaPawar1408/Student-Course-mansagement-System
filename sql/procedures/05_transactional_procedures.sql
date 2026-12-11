
-- =====================================================
-- SCMS: Transactional Stored Procedures
--
-- Call from a standalone database session.
-- Do not call inside Django transaction.atomic().
-- =====================================================

USE scms_db;

DROP PROCEDURE IF EXISTS sp_reassign_student_course;
DROP PROCEDURE IF EXISTS sp_bulk_reassign_students;

DELIMITER $$


-- Procedure 8: Reassign a single student

CREATE PROCEDURE sp_reassign_student_course(
    IN p_student_id BIGINT,
    IN p_new_course_id BIGINT,
    IN p_actor_id BIGINT
)
MODIFIES SQL DATA
SQL SECURITY INVOKER
BEGIN

    DECLARE v_old_course_id BIGINT DEFAULT NULL;
    DECLARE v_student_user_id BIGINT DEFAULT NULL;
    DECLARE v_target_course_id BIGINT DEFAULT NULL;
    DECLARE v_actor_id BIGINT DEFAULT NULL;
    DECLARE v_valid_user_id BIGINT DEFAULT NULL;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    -- Validate input parameters

    IF p_student_id IS NULL
       OR p_student_id <= 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Invalid student ID';

    END IF;

    IF p_new_course_id IS NULL
       OR p_new_course_id <= 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Invalid target course ID';

    END IF;

    -- Validate and lock administrator

    SELECT user_id
    INTO v_actor_id
    FROM users
    WHERE user_id = p_actor_id
      AND role = 'ADMIN'
      AND is_active = TRUE
    FOR UPDATE;

    IF v_actor_id IS NULL THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Active administrator account required';

    END IF;

    -- Lock the student record

    SELECT course_id, user_id
    INTO v_old_course_id, v_student_user_id
    FROM students
    WHERE student_id = p_student_id
    FOR UPDATE;

    IF v_old_course_id IS NULL THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Student not found';

    END IF;

    -- Verify student account integrity

    SELECT user_id
    INTO v_valid_user_id
    FROM users
    WHERE user_id = v_student_user_id
      AND role = 'STUDENT'
      AND is_staff = FALSE
      AND is_superuser = FALSE
    FOR UPDATE;

    IF v_valid_user_id IS NULL THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Invalid student account';

    END IF;

    -- Validate and lock target course

    SELECT course_id
    INTO v_target_course_id
    FROM courses
    WHERE course_id = p_new_course_id
    FOR UPDATE;

    IF v_target_course_id IS NULL THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Target course does not exist';

    END IF;

    -- Avoid unnecessary updates

    IF v_old_course_id <> p_new_course_id THEN

        UPDATE students
        SET
            course_id = p_new_course_id,
            updated_at = UTC_TIMESTAMP(6)
        WHERE student_id = p_student_id;

        -- Record audit information

        INSERT INTO audit_logs (
            actor_id,
            actor_id_snapshot,
            action,
            resource_type,
            resource_id,
            metadata,
            created_at
        )
        VALUES (
            p_actor_id,
            p_actor_id,
            'REASSIGN',
            'STUDENT',
            p_student_id,
            JSON_OBJECT(
                'old_course_id', v_old_course_id,
                'new_course_id', p_new_course_id
            ),
            UTC_TIMESTAMP(6)
        );

    END IF;

    COMMIT;

    SELECT
        'SUCCESS' AS status,
        p_student_id AS student_id,
        v_old_course_id AS old_course_id,
        p_new_course_id AS new_course_id,
        (v_old_course_id <> p_new_course_id)
            AS updated;

END$$


-- Procedure 9: Bulk course reassignment
-- Accepts a JSON array of 1 to 100 student IDs.

CREATE PROCEDURE sp_bulk_reassign_students(
    IN p_student_ids JSON,
    IN p_new_course_id BIGINT,
    IN p_actor_id BIGINT
)
MODIFIES SQL DATA
SQL SECURITY INVOKER
BEGIN

    DECLARE v_requested_count INT DEFAULT 0;
    DECLARE v_distinct_count INT DEFAULT 0;
    DECLARE v_invalid_count INT DEFAULT 0;
    DECLARE v_existing_count INT DEFAULT 0;
    DECLARE v_updated_count INT DEFAULT 0;
    DECLARE v_actor_id BIGINT DEFAULT NULL;
    DECLARE v_target_course_id BIGINT DEFAULT NULL;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    -- Validate JSON input

    IF p_student_ids IS NULL
       OR JSON_TYPE(p_student_ids) <> 'ARRAY' THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Student IDs must be a JSON array';

    END IF;

    SET v_requested_count =
        JSON_LENGTH(p_student_ids);

    IF v_requested_count < 1
       OR v_requested_count > 100 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Provide between 1 and 100 student IDs';

    END IF;

    -- Validate every JSON element before conversion

    SELECT COUNT(*)
    INTO v_invalid_count
    FROM JSON_TABLE(
        p_student_ids,
        '$[*]' COLUMNS (
            item_number FOR ORDINALITY
        )
    ) AS jt
    WHERE JSON_TYPE(
        JSON_EXTRACT(
            p_student_ids,
            CONCAT('$[', jt.item_number - 1, ']')
        )
    ) NOT IN ('INTEGER', 'UNSIGNED INTEGER')
    OR CAST(
        JSON_UNQUOTE(
            JSON_EXTRACT(
                p_student_ids,
                CONCAT('$[', jt.item_number - 1, ']')
            )
        ) AS DECIMAL(65, 0)
    ) NOT BETWEEN 1 AND 9223372036854775807;

    IF v_invalid_count > 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Student IDs must be positive integers';

    END IF;

    -- Reject duplicate student IDs

    SELECT COUNT(DISTINCT jt.student_id)
    INTO v_distinct_count
    FROM JSON_TABLE(
        p_student_ids,
        '$[*]' COLUMNS (
            student_id BIGINT PATH '$'
            ERROR ON EMPTY
            ERROR ON ERROR
        )
    ) AS jt;

    IF v_distinct_count <> v_requested_count THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Duplicate student IDs are not allowed';

    END IF;

    -- Validate administrator

    SELECT user_id
    INTO v_actor_id
    FROM users
    WHERE user_id = p_actor_id
      AND role = 'ADMIN'
      AND is_active = TRUE
    FOR UPDATE;

    IF v_actor_id IS NULL THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Active administrator account required';

    END IF;

    -- Validate target course

    IF p_new_course_id IS NULL
       OR p_new_course_id <= 0 THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Invalid target course ID';

    END IF;

    SELECT course_id
    INTO v_target_course_id
    FROM courses
    WHERE course_id = p_new_course_id
    FOR UPDATE;

    IF v_target_course_id IS NULL THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Target course does not exist';

    END IF;


    -- Verify and lock matching student accounts

    SELECT COUNT(*)
    INTO v_existing_count
    FROM students AS s
    INNER JOIN users AS u
        ON s.user_id = u.user_id
    WHERE s.student_id IN (
        SELECT requested.student_id
        FROM JSON_TABLE(
            p_student_ids,
            '$[*]'
            COLUMNS (
                student_id BIGINT PATH '$'
                ERROR ON EMPTY
                ERROR ON ERROR
            )
        ) AS requested
    )
    AND u.role = 'STUDENT'
    AND u.is_staff = FALSE
    AND u.is_superuser = FALSE
    FOR UPDATE OF s, u;

    IF v_existing_count <> v_requested_count THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'One or more student accounts are invalid';

    END IF;

    -- Update only students requiring reassignment

    UPDATE students AS s

    INNER JOIN JSON_TABLE(
        p_student_ids,
        '$[*]' COLUMNS (
            student_id BIGINT PATH '$'
            ERROR ON EMPTY
            ERROR ON ERROR
        )
    ) AS jt
        ON s.student_id = jt.student_id

    SET
        s.course_id = p_new_course_id,
        s.updated_at = UTC_TIMESTAMP(6)

    WHERE s.course_id <> p_new_course_id;

    SET v_updated_count = ROW_COUNT();

    -- Insert bulk operation audit log

    INSERT INTO audit_logs (
        actor_id,
        actor_id_snapshot,
        action,
        resource_type,
        resource_id,
        metadata,
        created_at
    )
    VALUES (
        p_actor_id,
        p_actor_id,
        'BULK_REASSIGN',
        'STUDENT',
        NULL,
        JSON_OBJECT(
            'student_ids', p_student_ids,
            'course_id', p_new_course_id,
            'requested_count', v_requested_count,
            'updated_count', v_updated_count,
            'unchanged_count',
                v_requested_count - v_updated_count
        ),
        UTC_TIMESTAMP(6)
    );

    COMMIT;

    SELECT
        'SUCCESS' AS status,
        p_new_course_id AS course_id,
        v_requested_count AS requested_count,
        v_updated_count AS updated_count,
        v_requested_count - v_updated_count
            AS unchanged_count;

END$$


DELIMITER ;
