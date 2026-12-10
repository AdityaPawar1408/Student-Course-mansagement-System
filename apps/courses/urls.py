from rest_framework.routers import DefaultRouter

from apps.courses.views import CourseViewSet


app_name = "courses"

router = DefaultRouter()

router.register(
    r"",
    CourseViewSet,
    basename="course"
)

urlpatterns = router.urls