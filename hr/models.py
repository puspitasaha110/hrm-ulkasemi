from django.db import models
import time, hashlib
from django.utils import timezone


def generate_hashed_unique_id():
    timestamp = str(int(time.time()))
    hash_object = hashlib.sha256(timestamp.encode())
    hashed_id = int(hash_object.hexdigest(), 16) % (10**8)
    return str(hashed_id)


class Project(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class user_roles(models.Model):
    role = models.CharField(max_length=30, null=True, blank=True)

    def __str__(self):
        return self.role or ""


class vendors(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.name or ""


class departments(models.Model):
    dept_id = models.CharField(max_length=100, null=True, blank=True)
    department = models.CharField(max_length=50, null=True)
    vendor = models.ManyToManyField(vendors, blank=True)

    def save(self, *args, **kwargs):
        if not self.dept_id and not self.pk:
            self.dept_id = generate_hashed_unique_id()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.department or ""


class designation(models.Model):
    des_id = models.CharField(max_length=100, null=True, blank=True)
    department = models.ForeignKey(departments, on_delete=models.CASCADE, related_name="designations")
    designation = models.CharField(max_length=50)

    def save(self, *args, **kwargs):
        if not self.des_id and not self.pk:
            self.des_id = generate_hashed_unique_id()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.designation


class Resource(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    department = models.ForeignKey(departments, on_delete=models.SET_NULL, null=True, related_name="resources")
    role = models.ForeignKey(user_roles, on_delete=models.SET_NULL, null=True, related_name="resources")
    designation = models.ForeignKey(designation, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return self.name or ""


class status(models.Model):
    status_name = models.CharField(max_length=50)
    status_type = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return f"{self.status_name} ({self.status_type})"


# ---------------- PROJECT RELATED ----------------


class phase(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="phases")

    phase_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    phase_name = models.CharField(max_length=255)

    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(default=timezone.now)

    status = models.ForeignKey(status, on_delete=models.SET_NULL, null=True)

    progress = models.PositiveIntegerField(default=0)

    created_on = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if not self.phase_id and not self.pk:
            self.phase_id = generate_hashed_unique_id()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.project.name} - {self.phase_name}"


class Milestone(models.Model):

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="milestones")

    milestone_name = models.CharField(max_length=255)
    milestone_date = models.DateField()

    phase = models.ForeignKey(phase, on_delete=models.CASCADE, related_name="milestones")

    status = models.ForeignKey(status, on_delete=models.SET_NULL, null=True)

    description = models.TextField(null=True, blank=True)

    created_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.milestone_name


class Severity(models.Model):
    name = models.CharField(max_length=50)
    level = models.IntegerField()

    def __str__(self):
        return self.name


class TrackerType(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Tracker(models.Model):

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="trackers")

    tracker_type = models.ForeignKey(TrackerType, on_delete=models.SET_NULL, null=True)

    title = models.CharField(max_length=255)

    description = models.TextField(null=True, blank=True)

    resolution_plan = models.TextField(null=True, blank=True)

    status = models.ForeignKey(status, on_delete=models.SET_NULL, null=True)

    severity = models.ForeignKey(Severity, on_delete=models.SET_NULL, null=True)

    owner = models.ForeignKey(Resource, on_delete=models.SET_NULL, null=True)

    created_on = models.DateField(default=timezone.now)

    due_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.title


class Task(models.Model):

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="tasks")

    task_name = models.CharField(max_length=255)

    description = models.TextField(null=True, blank=True)

    phase = models.ForeignKey(phase, on_delete=models.SET_NULL, null=True)

    milestone = models.ForeignKey(Milestone, on_delete=models.SET_NULL, null=True)

    status = models.ForeignKey(status, on_delete=models.SET_NULL, null=True)

    priority = models.ForeignKey(Severity, on_delete=models.SET_NULL, null=True)

    assigned_to = models.ManyToManyField(Resource, blank=True)

    due_date = models.DateField(default=timezone.now)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.task_name


class ExpenseCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Expense(models.Model):

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="expenses")

    item_name = models.CharField(max_length=255)

    cost = models.DecimalField(max_digits=10, decimal_places=2)

    category = models.ForeignKey(ExpenseCategory, on_delete=models.SET_NULL, null=True)

    incurred_by = models.ForeignKey(Resource, on_delete=models.SET_NULL, null=True)

    reason = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.item_name


class EventType(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Event(models.Model):

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="events")

    event_type = models.ForeignKey(EventType, on_delete=models.SET_NULL, null=True)

    title = models.CharField(max_length=200)

    event_datetime = models.DateTimeField()

    description = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class DocumentCategory(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Document(models.Model):

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="documents")

    title = models.CharField(max_length=255)

    category = models.ForeignKey(DocumentCategory, on_delete=models.SET_NULL, null=True)

    file = models.FileField(upload_to="documents/")

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title