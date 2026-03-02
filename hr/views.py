from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Document,DocumentCategory,Event,EventType,ClientFeedback,Category,CourseSession,Resource,SubSection,Products,Expense,Task,status,Tracker,ExpenseCategory,phase,Milestone,Severity, TrackerType,user_roles, departments, designation,meeting_room,meeting_minutes
import json
from django.utils import timezone
from datetime import timedelta
from datetime import datetime
# -----------------------------
# Resource APIs
# -----------------------------
def resource_list(request):
    resources = Resource.objects.select_related(
        'department', 'role', 'designation'
    )

    data = []
    for r in resources:
        data.append({
            'id': r.id,
            'name': r.name,
            'department': r.department.department if r.department else None,
            'role': r.role.role if r.role else None,
            'designation': r.designation.designation if r.designation else None,
        })

    return JsonResponse({'resources': data}, status=200)


@csrf_exempt
def resource_create(request):
    if request.method == 'POST':
        body = json.loads(request.body)

        resource = Resource.objects.create(
            name=body.get('name'),
            department=departments.objects.filter(id=body.get('department')).first(),
            role=user_roles.objects.filter(id=body.get('role')).first(),
            designation=designation.objects.filter(id=body.get('designation')).first(),
        )

        return JsonResponse({
            'message': 'Resource created successfully',
            'id': resource.id
        }, status=201)

    return JsonResponse({'error': 'Invalid request method'}, status=400)


@csrf_exempt
def resource_update(request, pk):
    if request.method == 'PUT':
        body = json.loads(request.body)
        resource = get_object_or_404(Resource, pk=pk)

        resource.name = body.get('name', resource.name)
        resource.department = departments.objects.filter(id=body.get('department')).first()
        resource.role = user_roles.objects.filter(id=body.get('role')).first()
        resource.designation = designation.objects.filter(id=body.get('designation')).first()
        resource.save()

        return JsonResponse({'message': 'Resource updated'}, status=200)

    return JsonResponse({'error': 'Invalid request method'}, status=400)


@csrf_exempt
def resource_delete(request, pk):
    if request.method == 'DELETE':
        resource = get_object_or_404(Resource, pk=pk)
        resource.delete()
        return JsonResponse({'message': 'Resource deleted'}, status=200)

    return JsonResponse({'error': 'Invalid request method'}, status=400)


# -----------------------------
# Department APIs
# -----------------------------
def department_list(request):
    depts = departments.objects.all()
    data = [{'id': d.id, 'department': d.department} for d in depts]
    return JsonResponse({'departments': data}, status=200)


@csrf_exempt
def department_create(request):
    if request.method == 'POST':
        body = json.loads(request.body)
        dept = departments.objects.create(department=body.get('department'))
        return JsonResponse({'id': dept.id, 'message': 'Department created'}, status=201)

    return JsonResponse({'error': 'Invalid request method'}, status=400)


# -----------------------------
# Role APIs
# -----------------------------
def role_list(request):
    roles = user_roles.objects.all()
    data = [{'id': r.id, 'role': r.role} for r in roles]
    return JsonResponse({'roles': data}, status=200)


@csrf_exempt
def role_create(request):
    if request.method == 'POST':
        body = json.loads(request.body)
        role = user_roles.objects.create(role=body.get('role'))
        return JsonResponse({'id': role.id, 'message': 'Role created'}, status=201)

    return JsonResponse({'error': 'Invalid request method'}, status=400)


# -----------------------------
# Designation APIs
# -----------------------------
def designation_list(request):
    des = designation.objects.all()
    data = [{'id': d.id, 'designation': d.designation} for d in des]
    return JsonResponse({'designations': data}, status=200)

@csrf_exempt
def designation_create(request):
    if request.method == "POST":
        try:
            body = json.loads(request.body)

            dept = departments.objects.get(id=body.get("department"))

            des = designation.objects.create(
                designation=body.get("designation"),
                department=dept
            )

            return JsonResponse({
                "message": "Designation created successfully",
                "id": des.id,
                "designation": des.designation,
                "department": des.department.department
            }, status=201)

        except departments.DoesNotExist:
            return JsonResponse({"error": "Department not found"}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
def meeting_room_create(request):
    if request.method == "POST":
        try:
            body = json.loads(request.body)

            room = meeting_room.objects.create(
                room_name=body.get("room_name"),
                room_type=body.get("room_type"),
                location=body.get("location"),
                meeting_link=body.get("meeting_link")
            )

            return JsonResponse({
                "message": "Meeting room created successfully",
                "id": room.id,
                "room_name": room.room_name,
                "room_type": room.room_type,
                "location": room.location,
                "meeting_link": room.meeting_link
            }, status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)    


@csrf_exempt
def meeting_create(request):
    if request.method == "POST":
        try:
            body = json.loads(request.body)

            # Get meeting room
            room = None
            if body.get("meeting_room"):
                room = meeting_room.objects.get(id=body.get("meeting_room"))

            # Create meeting_minutes object
            meeting = meeting_minutes.objects.create(
                meeting_name=body.get("meeting_name"),
                meeting_date=body.get("meeting_date"),
                start_time=body.get("start_time"),
                end_time=body.get("end_time"),
                medium=body.get("medium"),
                meeting_room=room,
                created_on=timezone.now()
            )

            # Add participants (ManyToMany)
            participants_ids = body.get("participants", [])
            participants = Resource.objects.filter(id__in=participants_ids)
            meeting.participants.set(participants)

            return JsonResponse({
                "message": "Meeting created successfully",
                "id": meeting.id,
                "meeting_name": meeting.meeting_name,
                "meeting_room": room.room_name if room else None,
                "participants": [p.id for p in participants]
            }, status=201)

        except meeting_room.DoesNotExist:
            return JsonResponse({"error": "Meeting room not found"}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
def meeting_edit(request, id):
    if request.method == "PUT":
        try:
            body = json.loads(request.body)

            # Get existing meeting
            meeting = meeting_minutes.objects.get(id=id)

            # Update basic fields if provided
            if body.get("meeting_name"):
                meeting.meeting_name = body.get("meeting_name")

            if body.get("meeting_date"):
                meeting.meeting_date = body.get("meeting_date")

            if body.get("start_time"):
                meeting.start_time = body.get("start_time")

            if body.get("end_time"):
                meeting.end_time = body.get("end_time")

            if body.get("medium"):
                meeting.medium = body.get("medium")

            # Update meeting room if provided
            if "meeting_room" in body:
                if body.get("meeting_room"):
                    room = meeting_room.objects.get(id=body.get("meeting_room"))
                    meeting.meeting_room = room
                else:
                    meeting.meeting_room = None

            meeting.save()

            # Update participants (ManyToMany)
            if "participants" in body:
                participants_ids = body.get("participants", [])
                participants = Resource.objects.filter(id__in=participants_ids)
                meeting.participants.set(participants)

            return JsonResponse({
                "message": "Meeting updated successfully",
                "id": meeting.id,
                "meeting_name": meeting.meeting_name,
                "meeting_room": meeting.meeting_room.room_name if meeting.meeting_room else None,
                "participants": [p.id for p in meeting.participants.all()]
            }, status=200)

        except meeting_minutes.DoesNotExist:
            return JsonResponse({"error": "Meeting not found"}, status=404)

        except meeting_room.DoesNotExist:
            return JsonResponse({"error": "Meeting room not found"}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)



@csrf_exempt
def status_create(request):
    if request.method == "POST":
        try:
            body = json.loads(request.body)

            status_name = body.get("status_name")
            status_type = body.get("status_type")

            # Validation
            if not status_name or not status_type:
                return JsonResponse(
                    {"error": "status_name and status_type are required"},
                    status=400
                )

            # Optional: Validate status_type value
            # valid_types = [choice[0] for choice in status.STATUS_TYPE_CHOICES]
            # if status_type not in valid_types:
            #     return JsonResponse(
            #         {"error": "Invalid status_type"},
            #         status=400
            #     )

            new_status = status.objects.create(
                status_name=status_name,
                status_type=status_type,
            )

            return JsonResponse({
                "message": "Status created successfully",
                "id": new_status.id,
                "status_name": new_status.status_name,
                "status_type": new_status.status_type,
            }, status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

def status_list(request):
    if request.method == "GET":
        try: 
            statuses = status.objects.all()

            data= []
            for s in statuses:
                data.append({
                    "id":s.id,
                    "status_name":s.status_name,
                    "status_type":s.status_type
                })
            return JsonResponse(data, safe=False, status=200) 
        except Exception as e:
            return JsonResponse({"error":str(e)},status=405)    
    return JsonResponse({"error": "Invalid request method"}, status=405)           



@csrf_exempt
def phase_create(request):
    if request.method == "POST":
        try:
            body = json.loads(request.body)

            # Convert date format (MM/DD/YYYY)
            start_date = datetime.strptime(body.get("start_date"), "%m/%d/%Y").date()
            end_date = datetime.strptime(body.get("end_date"), "%m/%d/%Y").date()

            if end_date < start_date:
                return JsonResponse({"error": "End date cannot be before start date"}, status=400)

            # Get status object
            status_obj = status.objects.get(id=body.get("status"))

            new_phase = phase.objects.create(
                phase_name=body.get("phase_name"),
                start_date=start_date,
                end_date=end_date,
                status=status_obj,
                progress=body.get("progress", 0)
            )

            return JsonResponse({
                "message": "Phase created successfully",
                "id": new_phase.id,
                "phase_name": new_phase.phase_name,
                "status": new_phase.status.status_name,
                "progress": new_phase.progress
            }, status=201)

        except status.DoesNotExist:
            return JsonResponse({"error": "Status not found"}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
def phase_edit(request, id):
    if request.method == "PUT":
        try:
            body = json.loads(request.body)

            # Get existing phase
            phase_obj = phase.objects.get(id=id)

            # Update phase_name
            if body.get("phase_name"):
                phase_obj.phase_name = body.get("phase_name")

            # Update dates if provided
            if body.get("start_date"):
                start_date = datetime.strptime(body.get("start_date"), "%m/%d/%Y").date()
                phase_obj.start_date = start_date
            else:
                start_date = phase_obj.start_date

            if body.get("end_date"):
                end_date = datetime.strptime(body.get("end_date"), "%m/%d/%Y").date()
                phase_obj.end_date = end_date
            else:
                end_date = phase_obj.end_date

            # Date validation
            if end_date < start_date:
                return JsonResponse({"error": "End date cannot be before start date"}, status=400)

            # Update status if provided
            if body.get("status"):
                status_obj = status.objects.get(id=body.get("status"))
                phase_obj.status = status_obj

            # Update progress if provided
            if body.get("progress") is not None:
                phase_obj.progress = body.get("progress")

            phase_obj.save()

            return JsonResponse({
                "message": "Phase updated successfully",
                "id": phase_obj.id,
                "phase_name": phase_obj.phase_name,
                "status": phase_obj.status.status_name if phase_obj.status else None,
                "progress": phase_obj.progress
            }, status=200)

        except phase.DoesNotExist:
            return JsonResponse({"error": "Phase not found"}, status=404)

        except status.DoesNotExist:
            return JsonResponse({"error": "Status not found"}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

def phase_list(request):
    phases = phase.objects.select_related('status').prefetch_related('milestones').all()

    data = []

    for p in phases:
        data.append({
            "id": p.id,
            "phase_name": p.phase_name,
            "start_date": str(p.start_date),
            "end_date": str(p.end_date),
            "status": p.status.status if p.status else None,
            "progress": p.progress,
            "milestone_count": p.milestones.count()
        })

    return JsonResponse({
        "phases": data
    })    

@csrf_exempt
def milestone_create(request):
    if request.method == "POST":
        try:
            body = json.loads(request.body)

            # Convert date
            milestone_date = datetime.strptime(
                body.get("milestone_date"),
                "%Y-%m-%d"
            ).date()

            # Get related objects
            status_obj = status.objects.get(id=body.get("status"))
            phase_obj = phase.objects.get(id=body.get("phase"))

            milestone = Milestone.objects.create(
                milestone_name=body.get("milestone_name"),
                milestone_date=milestone_date,
                status=status_obj,
                phase=phase_obj,
                description=body.get("description")
            )

            return JsonResponse({
                "message": "Milestone created successfully",
                "id": milestone.id,
                "milestone_name": milestone.milestone_name,
                "status": milestone.status.status_name,
                "phase": milestone.phase.phase_name
            }, status=201)

        except status.DoesNotExist:
            return JsonResponse({"error": "Status not found"}, status=404)

        except phase.DoesNotExist:
            return JsonResponse({"error": "Phase not found"}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
def milestone_edit(request, id):
    if request.method == "PUT":
        try:
            body = json.loads(request.body)

            # Get milestone
            milestone = Milestone.objects.get(id=id)

            # Update fields if provided
            if body.get("milestone_name"):
                milestone.milestone_name = body.get("milestone_name")

            if body.get("milestone_date"):
                milestone.milestone_date = datetime.strptime(
                    body.get("milestone_date"),
                    "%Y-%m-%d"
                ).date()

            if body.get("status"):
                milestone.status = status.objects.get(id=body.get("status"))

            if body.get("phase"):
                milestone.phase = phase.objects.get(id=body.get("phase"))

            if body.get("description") is not None:
                milestone.description = body.get("description")

            milestone.save()

            return JsonResponse({
                "message": "Milestone updated successfully",
                "id": milestone.id,
                "milestone_name": milestone.milestone_name,
                "status": milestone.status.status_name if milestone.status else None,
                "phase": milestone.phase.phase_name if milestone.phase else None
            }, status=200)

        except Milestone.DoesNotExist:
            return JsonResponse({"error": "Milestone not found"}, status=404)

        except status.DoesNotExist:
            return JsonResponse({"error": "Status not found"}, status=404)

        except phase.DoesNotExist:
            return JsonResponse({"error": "Phase not found"}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

# -------------------------
# List Milestones
# -------------------------
def milestone_list(request):
    milestones = Milestone.objects.select_related('status', 'phase').all()

    data = []
    for m in milestones:
        data.append({
            "id": m.id,
            "milestone_name": m.milestone_name,
            "milestone_date": str(m.milestone_date),
            "status": m.status.status_name if m.status else None,
            "phase": m.phase.phase_name if m.phase else None,
            "description": m.description
        })

    return JsonResponse({"milestones": data})    

@csrf_exempt
def add_tracker_type(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            name = data.get("name")

            if not name:
                return JsonResponse({"error": "Name is required"}, status=400)

            tracker_type = TrackerType.objects.create(name=name)

            return JsonResponse({
                "id": tracker_type.id,
                "name": tracker_type.name,
                "message": "TrackerType created successfully"
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)   


@csrf_exempt
def add_severity(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            name = data.get("name")
            level = data.get("level")

            if not name or level is None:
                return JsonResponse({"error": "Name and Level are required"}, status=400)

            severity = Severity.objects.create(name=name, level=level)

            return JsonResponse({
                "id": severity.id,
                "name": severity.name,
                "level": severity.level,
                "message": "Severity created successfully"
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)

def list_severities(request):
    if request.method == "GET":
        severities = Severity.objects.all().values("id", "name", "level")
        # Convert QuerySet to a list
        severity_list = list(severities)
        return JsonResponse({"severities": severity_list}, status=200)
    
    return JsonResponse({"error": "Only GET method allowed"}, status=405)

@csrf_exempt
def add_tracker(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            tracker_type_id = data.get("tracker_type")
            title = data.get("title")
            description = data.get("description")
            resolution_plan = data.get("resolution_plan")
            status_id = data.get("status")
            severity_id = data.get("severity")
            created_on = data.get("created_on")
            due_date = data.get("due_date")
            owner_id = data.get("owner")
            
            # Basic validation
            if not title or not created_on:
                return JsonResponse({"error": "Title and created_on required"}, status=400)

            tracker = Tracker.objects.create(
                tracker_type=TrackerType.objects.filter(id=tracker_type_id).first(),
                title=title,
                description=description,
                resolution_plan=resolution_plan,
                status=status.objects.filter(id=status_id).first(),
                severity=Severity.objects.filter(id=severity_id).first(),
                created_on=created_on,
                due_date=due_date,
                owner=Resource.objects.filter(id=owner_id).first()
            )

            return JsonResponse({
                "id": tracker.id,
                "message": "Tracker created successfully"
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)

@csrf_exempt
def edit_tracker(request, id):
    if request.method == "PUT":
        try:
            data = json.loads(request.body)

            tracker = Tracker.objects.get(id=id)

            # Update simple fields
            if data.get("title"):
                tracker.title = data.get("title")

            if data.get("description") is not None:
                tracker.description = data.get("description")

            if data.get("resolution_plan") is not None:
                tracker.resolution_plan = data.get("resolution_plan")

            if data.get("created_on"):
                tracker.created_on = data.get("created_on")

            if data.get("due_date"):
                tracker.due_date = data.get("due_date")

            # Update foreign keys
            if data.get("tracker_type"):
                tracker.tracker_type = TrackerType.objects.filter(
                    id=data.get("tracker_type")
                ).first()

            if data.get("status"):
                tracker.status = status.objects.filter(
                    id=data.get("status")
                ).first()

            if data.get("severity"):
                tracker.severity = Severity.objects.filter(
                    id=data.get("severity")
                ).first()

            if data.get("owner"):
                tracker.owner = Resource.objects.filter(
                    id=data.get("owner")
                ).first()

            tracker.save()

            return JsonResponse({
                "message": "Tracker updated successfully",
                "id": tracker.id,
                "title": tracker.title
            }, status=200)

        except Tracker.DoesNotExist:
            return JsonResponse({"error": "Tracker not found"}, status=404)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Only PUT method allowed"}, status=405)

def tracker_list(request):
    if request.method == "GET":
        trackers = Tracker.objects.all().select_related(
            "tracker_type", "status", "severity", "owner"
        )

        data = []
        for t in trackers:
            data.append({
                "id": t.id,
                "tracker_type": t.tracker_type.name if t.tracker_type else None,
                "title": t.title,
                "description": t.description,
                "resolution_plan": t.resolution_plan,
                "status": t.status.status_name if t.status else None,
                "severity": t.severity.name if t.severity else None,
                "created_on": t.created_on,
                "due_date": t.due_date,
                "owner": t.owner.name if t.owner else None,
                "created_at": t.created_at
            })

        return JsonResponse(data, safe=False)

    return JsonResponse({"error": "Only GET method allowed"}, status=405)

@csrf_exempt
def add_task(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            # Ensure input is list
            if not isinstance(data, list):
                return JsonResponse({"error": "Expected an array of task objects"}, status=400)

            created_tasks = []

            for item in data:
                task_name = item.get("task_name")
                description = item.get("description")
                phase_id = item.get("phase")
                milestone_id = item.get("milestone")
                status_id = item.get("status")
                severity_id = item.get("priority")
                due_date = item.get("due_date")
                assigned_ids = item.get("assigned_to", [])

                if not task_name:
                    return JsonResponse({"error": "task_name required in one of the objects"}, status=400)

                task = Task.objects.create(
                    task_name=task_name,
                    description=description,
                    phase=phase.objects.filter(id=phase_id).first(),
                    milestone=Milestone.objects.filter(id=milestone_id).first(),
                    status=status.objects.filter(id=status_id).first(),
                    priority=Severity.objects.filter(id=severity_id).first(),
                    due_date=due_date
                )

                # ManyToMany assignment
                if assigned_ids:
                    users = Resource.objects.filter(id__in=assigned_ids)
                    task.assigned_to.set(users)

                created_tasks.append(task.id)

            return JsonResponse({
                "message": "Tasks created successfully",
                "task_ids": created_tasks
            }, status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid method"}, status=405)

@csrf_exempt
def edit_task(request):
    if request.method == "PUT":
        try:
            data = json.loads(request.body)

            if not isinstance(data, list):
                return JsonResponse({"error": "Expected an array of task objects"}, status=400)

            updated_tasks = []

            for item in data:
                task_id = item.get("id")

                if not task_id:
                    return JsonResponse({"error": "Task id required"}, status=400)

                task = Task.objects.filter(id=task_id).first()

                if not task:
                    return JsonResponse({"error": f"Task with id {task_id} not found"}, status=404)

                # Update fields if provided
                if "task_name" in item:
                    task.task_name = item.get("task_name")

                if "description" in item:
                    task.description = item.get("description")

                if "phase" in item:
                    task.phase = phase.objects.filter(id=item.get("phase")).first()

                if "milestone" in item:
                    task.milestone = Milestone.objects.filter(id=item.get("milestone")).first()

                if "status" in item:
                    task.status = status.objects.filter(id=item.get("status")).first()

                if "priority" in item:
                    task.priority = Severity.objects.filter(id=item.get("priority")).first()

                if "due_date" in item:
                    task.due_date = item.get("due_date")

                task.save()

                # Update ManyToMany if provided
                if "assigned_to" in item:
                    assigned_ids = item.get("assigned_to", [])
                    users = Resource.objects.filter(id__in=assigned_ids)
                    task.assigned_to.set(users)

                updated_tasks.append(task.id)

            return JsonResponse({
                "message": "Tasks updated successfully",
                "task_ids": updated_tasks
            }, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Only PUT method allowed"}, status=405)

@csrf_exempt
def last_7_days_tasks(request):
    if request.method == "GET":
        try:
            today = timezone.now().date()
            seven_days_ago = today - timedelta(days=7)

            tasks = Task.objects.filter(
                due_date__range=[seven_days_ago, today]
            ).select_related('phase', 'milestone', 'status', 'priority')
            # print(tasks,'999')
            # print(seven_days_ago, today)
            # tasks = Task.objects.all().select_related(
            #     "phase", "milestone", "status", "priority"
            # ).prefetch_related("assigned_to")


            task_list = []

            for task in tasks:
                task_list.append({
                    "id": task.id,
                    "task_name": task.task_name,
                    "description": task.description,
                    "phase": task.phase.id if task.phase else None,
                    "milestone": task.milestone.id if task.milestone else None,
                    "status": task.status.id if task.status else None,
                    "priority": task.priority.id if task.priority else None,
                    "due_date": task.due_date,
                    "assigned_to": list(task.assigned_to.values("id", "name"))
                })

            return JsonResponse({
                "count": tasks.count(),
                "data": task_list
            })

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid method"}, status=405)

def task_list(request):
    if request.method == "GET":
        try:
            tasks = Task.objects.all().select_related(
                "phase", "milestone", "status", "priority"
            ).prefetch_related("assigned_to")

            data = []

            for t in tasks:
                assigned_users = [
                    {
                        "id": u.id,
                        "username": u.name
                    }
                    for u in t.assigned_to.all()
                ]

                data.append({
                    "id": t.id,
                    "task_name": t.task_name,
                    "description": t.description,
                    "phase": t.phase.phase_name if t.phase else None,
                    "milestone": t.milestone.milestone_name if t.milestone else None,
                    "status": t.status.status_name if t.status else None,
                    "priority": t.priority.name if t.priority else None,
                    "due_date": t.due_date,
                    "assigned_to": assigned_users,
                    "created_at": t.created_at
                })

            return JsonResponse(data, safe=False, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

# Expense category create
@csrf_exempt
def create_expense_category(request):
    if request.method == "POST":
        data = json.loads(request.body)
        name = data.get("name")

        if not name:
            return JsonResponse({"error": "Category name required"}, status=400)

        category, created = ExpenseCategory.objects.get_or_create(name=name)

        if created:
            return JsonResponse({"message": "Category created", "id": category.id})
        else:
            return JsonResponse({"message": "Category already exists"}, status=400)
        
def list_expense_category(request):
    categories = ExpenseCategory.objects.all().values("id", "name")
    return JsonResponse(list(categories), safe=False)

@csrf_exempt
def create_expense(request):
    if request.method == "POST":
        data = json.loads(request.body)

        item_name = data.get("item_name")
        cost = data.get("cost")
        category_id = data.get("category")
        incurred_by_id = data.get("incurred_by")
        reason = data.get("reason")

        if not item_name or not cost:
            return JsonResponse({"error": "item_name and cost required"}, status=400)

        category = ExpenseCategory.objects.filter(id=category_id).first()
        incurred_by = Resource.objects.filter(id=incurred_by_id).first()

        expense = Expense.objects.create(
            item_name=item_name,
            cost=cost,
            category=category,
            incurred_by=incurred_by,
            reason=reason
        )

        return JsonResponse({"message": "Expense created", "id": expense.id})
    
def list_expense(request):
    expenses = Expense.objects.select_related("category", "incurred_by").all()

    data = []
    for e in expenses:
        data.append({
            "id": e.id,
            "item_name": e.item_name,
            "cost": str(e.cost),
            "category": e.category.name if e.category else None,
            "incurred_by": e.incurred_by.name if e.incurred_by else None,
            "reason": e.reason,
            "created_at": e.created_at
        })

    return JsonResponse(data, safe=False)
        
@csrf_exempt
def create_product(request):
    if request.method == "POST":
        data = json.loads(request.body)

        product_name = data.get("product_name")
        quantity = data.get("quantity")
        status_id = data.get("status")
        category_id = data.get("category")

        if not product_name or quantity is None:
            return JsonResponse({"error": "product_name and quantity required"}, status=400)

        # ForeignKey fetch
        status_obj = status.objects.filter(id=status_id).first()
        category = ExpenseCategory.objects.filter(id=category_id).first()
        
        print(status_obj,'34443')
        product = Products.objects.create(
            product_name=product_name,
            quantity=quantity,
            status=status_obj,
            category=category
        )

        return JsonResponse({"message": "Product created", "id": product.id})
    
def list_product(request):
    products = Products.objects.select_related("status", "category").all()

    data = []
    for e in products:
        data.append({
            "id": e.id,
            "product_name": e.product_name,
            "quantity": e.quantity,
            "status": e.status.status_name if e.status else None,
            "category": e.category.name if e.category else None,
        })

    return JsonResponse(data, safe=False)  
  

@csrf_exempt
def create_sub_section(request):
    if request.method == "POST":
        data = json.loads(request.body)
        name = data.get("subtopic_name")

        if not name:
            return JsonResponse({"error": "Sub topic name required"}, status=400)

        category, created = SubSection.objects.get_or_create(subtopic_name=name)

        if created:
            return JsonResponse({"message": "Subtopic created", "id": category.id})
        else:
            return JsonResponse({"message": "Subtopic already exists"}, status=400)
        
def list_sub_topic(request):
    subSectionList = SubSection.objects.all().values("id", "subtopic_name")
    return JsonResponse(list(subSectionList), safe=False) 

@csrf_exempt
def create_course_session(request):
    if request.method == "POST":
        data = json.loads(request.body)

        label = data.get("label")
        title = data.get("title")
        target_date = data.get("target_date")
        status_id = data.get("status")
        description = data.get("description")
        sub_section_id = data.get("sub_section")
        trainee_ids = data.get("trainee_attendance", [])

        if not title:
            return JsonResponse({"error": "title required"}, status=400)

        # FK fetch
        status_obj = status.objects.filter(id=status_id).first()
        sub_section = SubSection.objects.filter(id=sub_section_id).first()

        # Create session
        session = CourseSession.objects.create(
            label=label,
            title=title,
            target_date=target_date,
            status=status_obj,
            description=description,
            sub_section=sub_section
        )

        # ManyToMany add
        if trainee_ids:
            trainees = Resource.objects.filter(id__in=trainee_ids)
            session.trainee_attendance.set(trainees)

        return JsonResponse({"message": "Course session created", "id": session.id})       


@csrf_exempt
def edit_course_session(request, session_id):
    if request.method == "PUT":
        try:
            data = json.loads(request.body)

            # Get existing session
            session = CourseSession.objects.filter(id=session_id).first()
            if not session:
                return JsonResponse({"error": "Session not found"}, status=404)

            # Get fields
            label = data.get("label")
            title = data.get("title")
            target_date = data.get("target_date")
            status_id = data.get("status")
            description = data.get("description")
            sub_section_id = data.get("sub_section")
            trainee_ids = data.get("trainee_attendance", [])

            # Update normal fields
            if label is not None:
                session.label = label

            if title is not None:
                session.title = title

            if target_date is not None:
                session.target_date = target_date

            if description is not None:
                session.description = description

            # Update FK: status
            if status_id is not None:
                status_obj = status.objects.filter(id=status_id).first()
                session.status = status_obj

            # Update FK: sub_section
            if sub_section_id is not None:
                sub_section = SubSection.objects.filter(id=sub_section_id).first()
                session.sub_section = sub_section

            session.save()

            # Update ManyToMany
            if trainee_ids is not None:
                trainees = Resource.objects.filter(id__in=trainee_ids)
                session.trainee_attendance.set(trainees)

            return JsonResponse({"message": "Course session updated successfully"})

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400) 
        

def list_course_session(request):
    sessions = CourseSession.objects.select_related(
        "status", "sub_section"
    ).prefetch_related("trainee_attendance")

    data = []
    for s in sessions:
        data.append({
            "id": s.id,
            "label": s.label,
            "title": s.title,
            "target_date": s.target_date,
            "status": s.status.status_name if s.status else None,
            "description": s.description,
            "sub_section": s.sub_section.subtopic_name if s.sub_section else None,
            "trainee_attendance": [t.name for t in s.trainee_attendance.all()]
        })

    return JsonResponse(data, safe=False)

@csrf_exempt
def category_add(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            category = Category.objects.create(
                category_name=data.get("category_name"),
            )

            return JsonResponse({
                "message": "Category added successfully",
                "id": category.id
            })

        except Exception as e:
            return JsonResponse({"error": str(e)})

    return JsonResponse({"error": "Invalid request"})

@csrf_exempt
def feedback_add(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"}, status=405)

    try:
        # Detect JSON or form-data
        if request.content_type == "application/json":
            data = json.loads(request.body)
            files = None
        else:
            data = request.POST
            files = request.FILES

        # Validate required fields
        if not data.get("feedback_date"):
            return JsonResponse({"error": "feedback_date is required"})

        if not data.get("client_name"):
            return JsonResponse({"error": "client is required"})

        if not data.get("category"):
            return JsonResponse({"error": "category is required"})

        # Get Client
     

        # Get Category
        try:
            category = Category.objects.get(id=data.get("category"))
        except Category.DoesNotExist:
            return JsonResponse({"error": "Invalid category ID"})

        # Get Milestone (Optional)
        milestone = None
        if data.get("milestone"):
            try:
                milestone = Milestone.objects.get(id=data.get("milestone"))
            except Milestone.DoesNotExist:
                return JsonResponse({"error": "Invalid milestone ID"})

        # Create Feedback
        feedback = ClientFeedback.objects.create(
            feedback_date=data.get("feedback_date"),
           client_name=data.get("client_name"),
            category=category,
            short_note=data.get("short_note"),
            applies_to_full_project=str(data.get("applies_to_full_project")).lower() == "true",
            milestone=milestone,
            proof=files.get("proof") if files else None
        )

        return JsonResponse({
            "message": "Feedback added successfully",
            "id": feedback.id
        })

    except Exception as e:
        return JsonResponse({"error": str(e)})
    
@csrf_exempt
def feedback_list(request):
    if request.method != "GET":
        return JsonResponse({"error": "Only GET method allowed"}, status=405)

    try:
        feedbacks = ClientFeedback.objects.select_related(
            "category", "milestone"
        ).all().order_by("-id")

        data = []

        for f in feedbacks:
            data.append({
                "id": f.id,
                "feedback_date": str(f.feedback_date),
                "client_name": f.client_name,
                "category": f.category.category_name if f.category else None,
                "short_note": f.short_note,
                "applies_to_full_project": f.applies_to_full_project,
                "milestone": f.milestone.milestone_name if f.milestone else None,
                "proof": f.proof.url if f.proof else None,
            })

        return JsonResponse({
            "success": True,
            "data": data
        })

    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })
@csrf_exempt
def feedback_edit(request, id):
    if request.method not in ["PUT", "POST"]:
        return JsonResponse({"error": "Only PUT or POST method allowed"}, status=405)

    try:
        # Get existing feedback
        try:
            feedback = ClientFeedback.objects.get(id=id)
        except ClientFeedback.DoesNotExist:
            return JsonResponse({"error": "Feedback not found"}, status=404)

        # Detect JSON or form-data
        if request.content_type == "application/json":
            data = json.loads(request.body)
            files = None
        else:
            data = request.POST
            files = request.FILES

        # Update feedback_date
        if data.get("feedback_date"):
            feedback.feedback_date = data.get("feedback_date")

        # Update client_name
        if data.get("client_name"):
            feedback.client_name = data.get("client_name")

        # Update category
        if data.get("category"):
            try:
                category = Category.objects.get(id=data.get("category"))
                feedback.category = category
            except Category.DoesNotExist:
                return JsonResponse({"error": "Invalid category ID"})

        # Update milestone (optional)
        if "milestone" in data:
            if data.get("milestone"):
                try:
                    milestone = Milestone.objects.get(id=data.get("milestone"))
                    feedback.milestone = milestone
                except Milestone.DoesNotExist:
                    return JsonResponse({"error": "Invalid milestone ID"})
            else:
                feedback.milestone = None

        # Update short_note
        if data.get("short_note") is not None:
            feedback.short_note = data.get("short_note")

        # Update applies_to_full_project
        if data.get("applies_to_full_project") is not None:
            feedback.applies_to_full_project = str(
                data.get("applies_to_full_project")
            ).lower() == "true"

        # Update proof file
        if files and files.get("proof"):
            feedback.proof = files.get("proof")

        feedback.save()

        return JsonResponse({
            "message": "Feedback updated successfully",
            "id": feedback.id
        })

    except Exception as e:
        return JsonResponse({"error": str(e)})    

@csrf_exempt
def event_type_add(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"}, status=405)

    try:
        if request.content_type == "application/json":
            data = json.loads(request.body)
        else:
            data = request.POST

        if not data.get("name"):
            return JsonResponse({"error": "name is required"})

        event_type = EventType.objects.create(
            name=data.get("name"),
        )

        return JsonResponse({
            "message": "Event Type added successfully",
            "id": event_type.id
        })

    except Exception as e:
        return JsonResponse({"error": str(e)})

@csrf_exempt
def event_type_list(request):
    if request.method != "GET":
        return JsonResponse({"error": "Only GET method allowed"}, status=405)

    try:
        event_types = EventType.objects.all().order_by("-id")

        data = []

        for e in event_types:
            data.append({
                "id": e.id,
                "name": e.name
            })

        return JsonResponse({
            "success": True,
            "data": data
        })

    except Exception as e:
        return JsonResponse({"error": str(e)})        
    
@csrf_exempt
def event_type_update(request, id):
    if request.method not in ["PUT", "POST"]:
        return JsonResponse({"error": "Only PUT or POST method allowed"}, status=405)

    try:
        try:
            event_type = EventType.objects.get(id=id)
        except EventType.DoesNotExist:
            return JsonResponse({"error": "Event Type not found"}, status=404)

        if request.content_type == "application/json":
            data = json.loads(request.body)
        else:
            data = request.POST

        if data.get("name"):
            event_type.name = data.get("name")

        if data.get("description") is not None:
            event_type.description = data.get("description")

        event_type.save()

        return JsonResponse({
            "message": "Event Type updated successfully"
        })

    except Exception as e:
        return JsonResponse({"error": str(e)})    

@csrf_exempt
def event_add(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"}, status=405)

    try:
        # Detect JSON or form-data
        if request.content_type == "application/json":
            data = json.loads(request.body)
        else:
            data = request.POST

        # Validate required fields
        if not data.get("title"):
            return JsonResponse({"error": "title is required"})
        if not data.get("event_datetime"):
            return JsonResponse({"error": "event_datetime is required"})
        if not data.get("event_type"):
            return JsonResponse({"error": "event_type is required"})

        # Get EventType
        try:
            event_type = EventType.objects.get(id=data.get("event_type"))
        except EventType.DoesNotExist:
            return JsonResponse({"error": "Invalid event_type ID"})

        # Create Event
        event = Event.objects.create(
            title=data.get("title"),
            event_type=event_type,
            event_datetime=data.get("event_datetime"),
            description=data.get("description")
        )

        return JsonResponse({
            "message": "Event added successfully",
            "id": event.id
        })

    except Exception as e:
        return JsonResponse({"error": str(e)})

@csrf_exempt
def event_list(request):
    if request.method != "GET":
        return JsonResponse({"error": "Only GET method allowed"}, status=405)

    try:
        events = Event.objects.select_related("event_type").all().order_by("-event_datetime")
        data = []

        for e in events:
            data.append({
                "id": e.id,
                "title": e.title,
                "event_type": e.event_type.name if e.event_type else None,
                "event_datetime": str(e.event_datetime),
                "description": e.description
            })

        return JsonResponse({
            "success": True,
            "data": data
        })

    except Exception as e:
        return JsonResponse({"error": str(e)})

@csrf_exempt
def event_update(request, id):
    if request.method not in ["PUT", "POST"]:
        return JsonResponse({"error": "Only PUT or POST method allowed"}, status=405)

    try:
        try:
            event = Event.objects.get(id=id)
        except Event.DoesNotExist:
            return JsonResponse({"error": "Event not found"}, status=404)

        # Detect JSON or form-data
        if request.content_type == "application/json":
            data = json.loads(request.body)
        else:
            data = request.POST

        # Update fields
        if data.get("title"):
            event.title = data.get("title")

        if data.get("event_datetime"):
            event.event_datetime = data.get("event_datetime")

        if data.get("description") is not None:
            event.description = data.get("description")

        if data.get("event_type"):
            try:
                event_type = EventType.objects.get(id=data.get("event_type"))
                event.event_type = event_type
            except EventType.DoesNotExist:
                return JsonResponse({"error": "Invalid event_type ID"})

        event.save()

        return JsonResponse({
            "message": "Event updated successfully",
            "id": event.id
        })

    except Exception as e:
        return JsonResponse({"error": str(e)})            


@csrf_exempt
def document_category_add(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            name = data.get("name")

            if not name:
                return JsonResponse({"error": "Category name is required"}, status=400)

            category = DocumentCategory.objects.create(
                name=name
            )

            return JsonResponse({
                "message": "Document Category created successfully",
                "id": category.id,
                "name": category.name
            }, status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

def document_category_list(request):
    if request.method == "GET":
        try:
            categories = DocumentCategory.objects.all().order_by("-id")

            data = []
            for category in categories:
                data.append({
                    "id": category.id,
                    "name": category.name
                })

            return JsonResponse({
                "message": "Document Category List",
                "data": data
            }, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

@csrf_exempt
def document_add(request):
    if request.method == "POST":
        try:
            title = request.POST.get("title")
            category_id = request.POST.get("category")
            file = request.FILES.get("file")

            if not title:
                return JsonResponse({"error": "Title is required"}, status=400)

            if not file:
                return JsonResponse({"error": "File is required"}, status=400)

            category = None
            if category_id:
                try:
                    category = DocumentCategory.objects.get(id=category_id)
                except DocumentCategory.DoesNotExist:
                    return JsonResponse({"error": "Category not found"}, status=404)

            document = Document.objects.create(
                title=title,
                category=category,
                file=file
            )

            return JsonResponse({
                "message": "Document uploaded successfully",
                "id": document.id,
                "title": document.title,
                "category": document.category.name if document.category else None,
                "file": document.file.url,
                "uploaded_at": document.uploaded_at
            }, status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

def document_list(request):
    if request.method == "GET":
        try:
            documents = Document.objects.select_related("category").all().order_by("-id")

            data = []
            for doc in documents:
                data.append({
                    "id": doc.id,
                    "title": doc.title,
                    "category": doc.category.name if doc.category else None,
                    "file": doc.file.url if doc.file else None,
                    "uploaded_at": doc.uploaded_at,
                    "updated_at": doc.updated_at,
                })

            return JsonResponse({
                "message": "Document List",
                "data": data
            }, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
def document_update(request, pk):
    if request.method == "POST":
        try:
            document = Document.objects.get(id=pk)

            title = request.POST.get("title")
            category_id = request.POST.get("category")
            file = request.FILES.get("file")

            # Update title if provided
            if title:
                document.title = title

            # Update category if provided
            if category_id:
                try:
                    category = DocumentCategory.objects.get(id=category_id)
                    document.category = category
                except DocumentCategory.DoesNotExist:
                    return JsonResponse({"error": "Category not found"}, status=404)

            # Update file if provided
            if file:
                document.file = file

            document.save()

            return JsonResponse({
                "message": "Document updated successfully",
                "id": document.id,
                "title": document.title,
                "category": document.category.name if document.category else None,
                "file": document.file.url if document.file else None,
                "updated_at": document.updated_at
            })

        except Document.DoesNotExist:
            return JsonResponse({"error": "Document not found"}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)