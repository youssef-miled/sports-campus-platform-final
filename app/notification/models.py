from django.db import models


class Notification(models.Model):
    player = models.ForeignKey(
        "accounts.Player", on_delete=models.CASCADE, related_name="notifications"
    )
    message = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.message

    def mark_as_read(self):
        self.is_read = True
        self.save()