from .models import Category, Notification


def categories_processor(request):
    return {
        "nav_categories": Category.objects.all()
    }




def notification_count(request):

    count = 0

    if request.user.is_authenticated:

        count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()

    return {
        'notification_count': count
    }