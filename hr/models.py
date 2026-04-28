
from django.db import models
import time, hashlib
from django.utils import timezone

# Utility function for generating unique IDs
def generate_hashed_unique_id():
    timestamp = str(int(time.time()))
    hash_object = hashlib.sha256(timestamp.encode())
    hashed_id = int(hash_object.hexdigest(), 16) % (10**8)
    return str(hashed_id)


class user_roles(models.Model):
    role = models.CharField(max_length=30, default='', null=True)

    def __str__(self):
        return f'{self.role}'


class vendors(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.name or ''


class departments(models.Model):
    dept_id = models.CharField(max_length=100, default='', null=True, blank=True)
    department = models.CharField(max_length=50, default='', null=True)
    vendor = models.ManyToManyField(vendors, blank=True)

    def __str__(self):
        return self.department or ''

    def save(self, *args, **kwargs):
        if not self.dept_id and not self.pk:
            self.dept_id = generate_hashed_unique_id()
        super().save(*args, **kwargs)


class designation(models.Model):
    des_id = models.CharField(max_length=100, default='', null=True, blank=True)

    department = models.ForeignKey(
        departments,
        on_delete=models.CASCADE,
        related_name='designations'
    )

    designation = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.designation} - {self.department.department}"

    def save(self, *args, **kwargs):
        if not self.des_id and not self.pk:
            self.des_id = generate_hashed_unique_id()
        super().save(*args, **kwargs)



class Resource(models.Model):
    name = models.CharField(max_length=100, default='', null=True, blank=True)
    department = models.ForeignKey(departments, on_delete=models.SET_NULL, null=True, blank=True, related_name='resources')
    role = models.ForeignKey(user_roles, on_delete=models.SET_NULL, null=True, blank=True, related_name='resources')
    designation = models.ForeignKey(designation, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name or ''


class meeting_room(models.Model):
    room_name = models.CharField(max_length=100, unique=True)
    room_type = models.CharField(max_length=20, null=True, blank=True )
    location = models.CharField(max_length=255, null=True, blank=True)  # For offline rooms
    meeting_link = models.URLField(null=True, blank=True)               # For online meetings

    def __str__(self):
        return self.room_name


class meeting_minutes(models.Model):
    meeting_name = models.CharField(max_length=255)
    meeting_date = models.DateField()
    participants = models.ManyToManyField(Resource, related_name='meetings')
    start_time = models.TimeField()
    end_time = models.TimeField()
    medium = models.CharField(max_length=50)   # Online / Offline / Hybrid
    meeting_room = models.ForeignKey(meeting_room, on_delete=models.SET_NULL, null=True, blank=True,  related_name='meetings' )
    created_on = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.meeting_name

class SessionStatus(models.Model):
    name = models.CharField(max_length=50, unique=True, default='', null=True, blank=True)
    code = models.CharField(max_length=20, unique=True, default='', null=True, blank=True)
    order = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.name or ''

# class status(models.Model):
#     status = models.CharField(max_length = 30, default = '', null = True)
#     def __str__(self):
#         return f'{self.status}'


class status(models.Model):

    status_name = models.CharField(max_length=50)
    status_type = models.CharField(max_length=20,null=True, blank=True)
    def __str__(self):
        return f"{self.status_name} ({self.status_type})"


class phase(models.Model):
    phase_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    phase_name = models.CharField(max_length=255)
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(default=timezone.now)
    status = models.ForeignKey(status, on_delete=models.CASCADE, null=True)
    progress = models.PositiveIntegerField(default=0, help_text="Progress percentage (0–100)")
    created_on = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.phase_name} - {self.project}"

    def save(self, *args, **kwargs):
        if not self.phase_id and not self.pk:
            self.phase_id = generate_hashed_unique_id()
        super().save(*args, **kwargs)

class Milestone(models.Model):
    milestone_name = models.CharField(max_length=255)
    milestone_date = models.DateField()
    status = models.ForeignKey(status, on_delete=models.SET_NULL,null=True,related_name='milestones' )
    phase = models.ForeignKey( phase, on_delete=models.CASCADE,related_name='milestones')
    description = models.TextField(null=True, blank=True)
    created_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.milestone_name} - {self.phase.phase_name}"


class TrackerType(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class Severity(models.Model):
    name = models.CharField(max_length=50)
    level = models.IntegerField()   # For sorting (1=Low, 2=Medium, 3=High)

    def __str__(self):
        return self.name

class Tracker(models.Model):
    tracker_type = models.ForeignKey(TrackerType, on_delete=models.SET_NULL, null=True, related_name='trackers')
    title = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    resolution_plan = models.TextField(null=True, blank=True)
    status = models.ForeignKey(status, on_delete=models.SET_NULL, null=True, related_name='trackers')
    severity = models.ForeignKey(Severity, on_delete=models.SET_NULL, null=True, related_name='trackers')
    created_on = models.DateField(default=timezone.now)
    due_date = models.DateField(null=True, blank=True)
    owner = models.ForeignKey(Resource, on_delete=models.SET_NULL, null=True, related_name='assigned_trackers')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title



class Task(models.Model):
    task_name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    phase = models.ForeignKey(phase, on_delete=models.SET_NULL, null=True)
    milestone = models.ForeignKey(Milestone, on_delete=models.SET_NULL, null=True)
    status = models.ForeignKey(status, on_delete=models.SET_NULL, null=True)
    priority = models.ForeignKey(Severity, on_delete=models.SET_NULL, null=True)

    due_date = models.DateField(default=timezone.now)

    assigned_to = models.ManyToManyField(Resource, blank=True)

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.task_name
    
class ExpenseCategory(models.Model):
    name = models.CharField(max_length=100,unique=True) 

    def __str__(self):
        return self.name


class Expense(models.Model):
    item_name = models.CharField(max_length=255)
    cost = models.DecimalField(max_digits=10, decimal_places=2)

    category = models.ForeignKey(ExpenseCategory, on_delete=models.SET_NULL,null=True,related_name="expenses" )

    incurred_by = models.ForeignKey(Resource, on_delete=models.SET_NULL,null=True,related_name="expenses")

    reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.item_name

class Products(models.Model):
    product_name = models.CharField(max_length=100,unique=True) 
    category = models.ForeignKey(ExpenseCategory, on_delete=models.SET_NULL,null=True,related_name="product" )
    quantity = models.IntegerField(default=0)
    status = models.ForeignKey(status, on_delete=models.SET_NULL, null=True)
    def __str__(self):
        return self.name
    
class SubSection(models.Model):
    subtopic_name = models.CharField(max_length=255)

    def __str__(self):
        return self.subtopic_name
        
class CourseSession(models.Model):
    label = models.CharField(max_length=100)
    title = models.CharField(max_length=255)
    target_date = models.DateField()

    status = models.ForeignKey(status, on_delete=models.SET_NULL, null=True, related_name="sessions")

    description = models.TextField(blank=True, null=True)

    sub_section = models.ForeignKey(SubSection,on_delete=models.SET_NULL,null=True, related_name="sessions")

    trainee_attendance = models.ManyToManyField(Resource, blank=True,related_name="course_sessions")

    def __str__(self):
        return self.title

class Category(models.Model):
    category_name = models.CharField(max_length=50)

    def __str__(self):
        return self.category_name
    

class ClientFeedback(models.Model):
    feedback_date = models.DateField()
    client_name = models.CharField(max_length=255,null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    short_note = models.TextField()
    applies_to_full_project = models.BooleanField(default=False)
    milestone = models.ForeignKey(Milestone, on_delete=models.SET_NULL, null=True, blank=True)
    proof = models.ImageField(upload_to='feedback_proofs/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class EventType(models.Model):

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name    

class Event(models.Model):

    event_type = models.ForeignKey(EventType,on_delete=models.SET_NULL,null=True,related_name="events")

    title = models.CharField(max_length=200)

    event_datetime = models.DateTimeField()

    description = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title    

class DocumentCategory(models.Model):
    name = models.CharField(max_length=100)  # Category name (e.g., Report, Invoice)

    def __str__(self):
        return self.name    



class Document(models.Model):
    title = models.CharField(max_length=255)  # Document title
    category = models.ForeignKey(DocumentCategory, on_delete=models.SET_NULL, null=True, blank=True)  # Link to category
    file = models.FileField(upload_to='documents/')  # Uploaded file
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)        
    
    def __str__(self):
        return self.title

class Project(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name    

class DifficultyStatus(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name    
    
class DailyUpdate(models.Model):

    status = models.ForeignKey(status, on_delete=models.SET_NULL, null=True)

    project = models.ForeignKey(Project, on_delete=models.CASCADE)

    skip = models.BooleanField(default=False)

    update_details = models.TextField()

    hours = models.FloatField()

    difficultyStatus = models.ForeignKey(DifficultyStatus,on_delete=models.SET_NULL,null=True,blank=True)

    created_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.project.name} - {self.created_at}"    
    
class SubordinateProjectUpdate(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='updates')
    member = models.ForeignKey(Resource, on_delete=models.SET_NULL, null=True, blank=True, related_name='project_updates')
    task_update_details = models.TextField()
    overall_summary = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        member_name = self.member.name if self.member else "Unknown"
        return f"{self.project.name} - {member_name}"    