from django.http import JsonResponse
from rest_framework.decorators import api_view
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Project,SubordinateProjectUpdate, DifficultyStatus, DailyUpdate,Document,DocumentCategory,Event,EventType,ClientFeedback,Category,CourseSession,Resource,SubSection,Products,Expense,Task,status,Tracker,ExpenseCategory,phase,Milestone,Severity, TrackerType,user_roles, departments, designation,meeting_room,meeting_minutes
from django.utils import timezone
from datetime import timedelta
from datetime import datetime
import base64
import json
# import generated.proto.meeting_room_pb2 as pb
from django.http import HttpResponse
# -----------------------------
# Resource APIs
# -----------------------------

def encode_response(data):
    json_string = json.dumps(data)
    encoded = base64.b64encode(json_string.encode()).decode()
    return {"data": encoded}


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

        return JsonResponse(
                ({
                    "resouces": data,
                }),
                status=201
            )


@csrf_exempt
def resource_create(request):
    """
    Create a new Resource safely using JSON, form-data, or GET params.
    """
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method"}, status=405)

    try:
        # Detect JSON or form-data
        data = {}
        if request.content_type == "application/json":
            import json
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                pass  # fallback to form-data below

        # If JSON empty or not sent, fallback to POST or GET
        if not data:
            data = request.POST or request.GET

        # Required field: name
        name = data.get("name")
        if not name:
            return JsonResponse({"error": "Resource name is required"}, status=400)

        # Optional fields: department, role, designation
        dept = departments.objects.filter(id=data.get("department")).first()
        role = user_roles.objects.filter(id=data.get("role")).first()
        desig = designation.objects.filter(id=data.get("designation")).first()

        resource = Resource.objects.create(
            name=name,
            department=dept,
            role=role,
            designation=desig,
        )

        return JsonResponse({
            "message": "Resource created successfully",
            "id": resource.id
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    
@csrf_exempt
def resource_update(request, pk):
    if request.method == 'PUT':
        # Try JSON first
        try:
            body = json.loads(request.body)
        except (json.JSONDecodeError, TypeError):
            body = request.PUT if hasattr(request, 'PUT') else {}
        
        # Fallback to GET parameters if needed
        name = body.get('name') or request.GET.get('name')
        department_id = body.get('department') or request.GET.get('department')
        role_id = body.get('role') or request.GET.get('role')
        designation_id = body.get('designation') or request.GET.get('designation')
        
        resource = get_object_or_404(Resource, pk=pk)
        resource.name = name or resource.name
        resource.department = departments.objects.filter(id=department_id).first() if department_id else resource.department
        resource.role = user_roles.objects.filter(id=role_id).first() if role_id else resource.role
        resource.designation = designation.objects.filter(id=designation_id).first() if designation_id else resource.designation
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
     
    """
    Retrieve list of all Departments.

    This API endpoint returns all department records
    in the database.
    Endpoint:departments/
    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "departments": [
                      {
                          "id": <department_id>,
                          "department": <department_name>
                      }
                  ]
              }
    """
    depts = departments.objects.all()
    data = [{'id': d.id, 'department': d.department} for d in depts]
    return JsonResponse(
         encode_response({'departments': data}), status=200)


@api_view(['POST'])
def department_create(request):
    """
    Create a new Department.
    Accepts JSON, form-data, or query parameters.
    Endpoint: departments/create/
    """
    try:
        # Use request.data to safely handle JSON, form-data, or query params
        dept_name = request.data.get("department")

        # Validation
        if not dept_name:
            return JsonResponse({"error": "Department name is required"}, status=400)

        # Create Department
        dept = departments.objects.create(department=dept_name)

        return JsonResponse({
            "id": dept.id,
            "message": "Department created successfully"
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
# -----------------------------
# Role APIs
# -----------------------------
def role_list(request):
    """
    Retrieve list of all User Roles.

    This API endpoint returns all user_roles records
    in the database.

    Endpoint:roles/

    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "roles": [
                      {
                          "id": <role_id>,
                          "role": <role_name>
                      }
                  ]
              }
    """
    roles = user_roles.objects.all()
    data = [{'id': r.id, 'role': r.role} for r in roles]
    return JsonResponse( encode_response({'roles': data}), status=200)


@csrf_exempt
@api_view(['POST'])
def role_create(request):
    """
    Create a new User Role.
    Accepts JSON, form-data, or query params.
    Endpoint: roles/create/
    """
    try:
        # Use request.data to safely handle JSON, form-data, or query params
        role_name = request.data.get("role")

        # Validation
        if not role_name:
            return JsonResponse({"error": "role is required"}, status=400)

        # Create role
        role = user_roles.objects.create(role=role_name)

        return JsonResponse({
            "id": role.id,
            "message": "Role created"
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
# -----------------------------
# Designation APIs
# -----------------------------
def designation_list(request):
    """
    Retrieve list of all Designations.

    This API endpoint returns all designations along with their associated departments.
    Endpoint:designations/
    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "designations": [
                      {
                          "id": <designation_id>,
                          "designation": <designation_name>
                      }
                  ]
              }
    """
    des = designation.objects.all()
    data = [{'id': d.id, 'designation': d.designation} for d in des]
    return JsonResponse( encode_response({'designations': data}), status=200)

@csrf_exempt
@api_view(['POST'])
def designation_create(request):
    """
    Create a new Designation.
    Accepts JSON, form-data, or query params.
    Endpoint: designations/create/
    """
    try:
        # request.data works for JSON, form-data, or query params
        designation_name = request.data.get("designation")
        department_id = request.data.get("department")

        # Validation
        if not designation_name:
            return JsonResponse({"error": "designation is required"}, status=400)
        if not department_id:
            return JsonResponse({"error": "department is required"}, status=400)

        # Get department
        try:
            dept = departments.objects.get(id=department_id)
        except departments.DoesNotExist:
            return JsonResponse({"error": "Department not found"}, status=404)

        # Create designation
        des = designation.objects.create(
            designation=designation_name,
            department=dept
        )

        return JsonResponse({
            "message": "Designation created successfully",
            "id": des.id,
            "designation": des.designation,
            "department": des.department.department
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    

# @csrf_exempt
# def meeting_room_create(request):
#     """
#     Create a new Meeting Room.

#     This API endpoint accepts a POST request with JSON data
#     and creates a meeting room record.

#     Endpoint:meeting-rooms/create/

#     Expected JSON Payload:
#         {
#             "room_name": "Room Name",
#             "room_type": "Room Type",
#             "location": "Room Location",
#             "meeting_link": "Optional meeting link"
#         }
#     JSON:
#     {
#     "room_name": "Conference Room A",
#     "room_type": "Offline",
#     "location": "2nd Floor, Building 1",
#     "meeting_link": ""
#     }

#     Request Method:
#         POST

#     Returns:
#         201 - Meeting room created successfully
#               {
#                   "message": "Meeting room created successfully",
#                   "id": <room_id>,
#                   "room_name": <room_name>,
#                   "room_type": <room_type>,
#                   "location": <location>,
#                   "meeting_link": <meeting_link>
#               }

#         400 - Validation error or exception
#         405 - Invalid request method
#     """

  

#     room_obj = meeting_room.objects.create( 

#         room_name="Board Room", 

#         room_type="offline", 

#         location="Floor 2" 

#     ) 

  

#     room = meeting_room( 

#         id=room_obj.id, 

#         room_name=room_obj.room_name, 

#         room_type=room_obj.room_type or "", 

#         location=room_obj.location or "", 

#         meeting_link=room_obj.meeting_link or "" 

#     ) 

  

#     response = pb( 

#         message="Meeting room created successfully", 

#         room=room 

#     ) 

  

#     return HttpResponse( 

#         response.SerializeToString(), 

#         content_type="application/x-protobuf" 

#     ) 


@csrf_exempt
@api_view(['POST'])
def meeting_create(request):
    """
    Create a new Meeting.
    Accepts JSON, form-data, or query params.
    Endpoint: meetings/create/
    """
    try:
        # request.data works for JSON, form-data, or query params
        meeting_name = request.data.get("meeting_name")
        meeting_date = request.data.get("meeting_date")
        start_time = request.data.get("start_time")
        end_time = request.data.get("end_time")
        medium = request.data.get("medium")
        room_id = request.data.get("meeting_room")
        participants_ids = request.data.get("participants", [])

        # Validation
        if not meeting_name:
            return JsonResponse({"error": "meeting_name is required"}, status=400)
        if not meeting_date:
            return JsonResponse({"error": "meeting_date is required"}, status=400)
        if not start_time:
            return JsonResponse({"error": "start_time is required"}, status=400)
        if not end_time:
            return JsonResponse({"error": "end_time is required"}, status=400)
        if not medium:
            return JsonResponse({"error": "medium is required"}, status=400)

        # Get meeting room
        room = None
        if room_id:
            try:
                room = meeting_room.objects.get(id=room_id)
            except meeting_room.DoesNotExist:
                return JsonResponse({"error": "Meeting room not found"}, status=404)

        # Create meeting
        meeting = meeting_minutes.objects.create(
            meeting_name=meeting_name,
            meeting_date=meeting_date,
            start_time=start_time,
            end_time=end_time,
            medium=medium,
            meeting_room=room,
            created_on=timezone.now()
        )

        # Add participants
        if participants_ids:
            participants = Resource.objects.filter(id__in=participants_ids)
            meeting.participants.set(participants)
        else:
            participants = []

        return JsonResponse({
            "message": "Meeting created successfully",
            "id": meeting.id,
            "meeting_name": meeting.meeting_name,
            "meeting_room": room.room_name if room else None,
            "participants": [p.id for p in participants]
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
def meeting_edit(request, id):
    """
    Update an existing Meeting.

    This API endpoint accepts a PUT request with JSON data,
    updates a meeting_minutes record by ID, including participants and meeting room.
    
    Endpoint:meeting/edit/<int:id>/

    URL Parameter:
        id : integer (Meeting ID)

    Optional Fields:
        meeting_name  : string
        meeting_date  : YYYY-MM-DD
        start_time    : HH:MM
        end_time      : HH:MM
        medium        : string
        meeting_room  : integer (room_id) or null
        participants  : list of resource IDs
    JSON:

    Request Method:
        PUT

    Returns:
        200 - Meeting updated successfully
              {
                  "message": "Meeting updated successfully",
                  "id": <meeting_id>,
                  "meeting_name": <meeting_name>,
                  "meeting_room": <room_name or None>,
                  "participants": [<resource_id>, ...]
              }

        404 - Meeting or meeting room not found
        400 - Validation error or exception
        405 - Invalid request method
    """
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

            return JsonResponse(
                 encode_response({
                "message": "Meeting updated successfully",
                "id": meeting.id,
                "meeting_name": meeting.meeting_name,
                "meeting_room": meeting.meeting_room.room_name if meeting.meeting_room else None,
                "participants": [p.id for p in meeting.participants.all()]
            }), status=200)
        
        except meeting_room.DoesNotExist:
            return JsonResponse({"error": "Meeting room not found"}, status=404)
        except json.JSONDecodeError:
            return JsonResponse( encode_response({"error": "Invalid JSON"}), status=400)
        except Exception as e:
            return JsonResponse( encode_response({"error": str(e)}), status=400)

    #     except meeting_minutes.DoesNotExist:
    #         return JsonResponse({"error": "Meeting not found"}, status=404)

    #     except meeting_room.DoesNotExist:
    #         return JsonResponse({"error": "Meeting room not found"}, status=404)

    #     except Exception as e:
    #         return JsonResponse({"error": str(e)}, status=400)

    # return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
@api_view(['POST'])
def status_create(request):
    """
    Create a new Status.
    Works with JSON, form-data, or query params.
    Endpoint: status/create/
    """
    try:
        # request.data works for JSON, form-data, or query params
        status_name = request.data.get("status_name")
        status_type = request.data.get("status_type")

        # Validation
        if not status_name or not status_type:
            return JsonResponse(
                {"error": "status_name and status_type are required"},
                status=400
            )

        # Create Status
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

@api_view(["GET"])
def status_list(request):
    """
    Retrieve list of all Status records.

    This API endpoint returns all statuses in the database.
    Endpoint: status/list/
    Request Method:
        GET

    Returns:
        200 - Success
              [
                  {
                      "id": <status_id>,
                      "status_name": <status_name>,
                      "status_type": <status_type>
                  },
                  ...
              ]

        405 - Invalid request method or exception
    """
    try:
        statuses = status.objects.all()

        data = []
        for s in statuses:
            data.append({
                "id": s.id,
                "status_name": s.status_name,
                "status_type": s.status_type
            })

        return JsonResponse(encode_response(data), safe=False, status=200)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=405)          



@csrf_exempt
@api_view(["POST"])
def phase_create(request):
    """
    Create a new Phase.

    Endpoint: phases/create/
    Date format: MM/DD/YYYY
    """
    try:
        # Use request.data for DRF-safe access
        body = request.data

        phase_name = body.get("phase_name")
        start_date_str = body.get("start_date")
        end_date_str = body.get("end_date")
        status_id = body.get("status")
        progress = body.get("progress", 0)

        if not all([phase_name, start_date_str, end_date_str, status_id]):
            return JsonResponse({"error": "Missing required fields"}, status=400)

        # Convert date strings to date objects
        start_date = datetime.strptime(start_date_str, "%m/%d/%Y").date()
        end_date = datetime.strptime(end_date_str, "%m/%d/%Y").date()

        if end_date < start_date:
            return JsonResponse({"error": "End date cannot be before start date"}, status=400)

        # Get status object
        status_obj = status.objects.get(id=status_id)

        new_phase = phase.objects.create(
            phase_name=phase_name,
            start_date=start_date,
            end_date=end_date,
            status=status_obj,
            progress=progress
        )

        return JsonResponse(({
            "message": "Phase created successfully",
            "id": new_phase.id,
            "phase_name": new_phase.phase_name,
            "status": new_phase.status.status_name,
            "progress": new_phase.progress
        }), status=201)

    except status.DoesNotExist:
        return JsonResponse({"error": "Status not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

# @api_view(["GET"])
# def phase_list(request):
#     """
#     List all Phases.
#     Endpoint: phases/list/
#     """
#     try:
#         phases = phase.objects.all().order_by("start_date")
#         print(phases,'phases')
#         data = []
#         for p in phases:
#             data.append({
#                 "id": p.id,
#                 "phase_name": p.phase_name,
#                 "start_date": p.start_date.strftime("%m/%d/%Y"),
#                 "end_date": p.end_date.strftime("%m/%d/%Y"),
#                 "status": p.status.status_name if p.status else None,  # <- corrected here
#                 "progress": p.progress
#             })

#         return JsonResponse(encode_response(data), safe=False, status=200)

#     except Exception as e:
#         return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@api_view(["PUT"])
def phase_edit(request, id):
    """
    Update an existing Phase.

    Endpoint: phase/edit/<int:id>/
    Accepts JSON or form data.
    """
    try:
        body = request.data  # DRF-safe access

        # Get existing phase
        phase_obj = phase.objects.get(id=id)

        # Update phase_name
        phase_name = body.get("phase_name")
        if phase_name:
            phase_obj.phase_name = phase_name

        # Update start_date if provided
        start_date_str = body.get("start_date")
        if start_date_str:
            start_date = datetime.strptime(start_date_str, "%m/%d/%Y").date()
            phase_obj.start_date = start_date
        else:
            start_date = phase_obj.start_date

        # Update end_date if provided
        end_date_str = body.get("end_date")
        if end_date_str:
            end_date = datetime.strptime(end_date_str, "%m/%d/%Y").date()
            phase_obj.end_date = end_date
        else:
            end_date = phase_obj.end_date

        # Date validation
        if end_date < start_date:
            return JsonResponse({"error": "End date cannot be before start date"}, status=400)

        # Update status if provided
        status_id = body.get("status")
        if status_id:
            status_obj = status.objects.get(id=status_id)
            phase_obj.status = status_obj

        # Update progress if provided
        progress = body.get("progress")
        if progress is not None:
            phase_obj.progress = progress

        phase_obj.save()

        return JsonResponse(({
            "message": "Phase updated successfully",
            "id": phase_obj.id,
            "phase_name": phase_obj.phase_name,
            "status": phase_obj.status.status_name if phase_obj.status else None,
            "progress": phase_obj.progress
        }), status=200)

    except phase.DoesNotExist:
        return JsonResponse({"error": "Phase not found"}, status=404)

    except status.DoesNotExist:
        return JsonResponse({"error": "Status not found"}, status=404)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

def phase_list(request):
    """
    Retrieve list of all Phases.

    This API endpoint returns all phase records,
    including related status and milestone count.
    Endpoint:phase/list/
    Optimization:
        - Uses select_related('status')
        - Uses prefetch_related('milestones')

    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "phases": [
                      {
                          "id": <phase_id>,
                          "phase_name": <phase_name>,
                          "start_date": <YYYY-MM-DD>,
                          "end_date": <YYYY-MM-DD>,
                          "status": <status_name>,
                          "progress": <progress>,
                          "milestone_count": <integer>
                      }
                  ]
              }
    """
    phases = phase.objects.select_related('status').prefetch_related('milestones').all()

    data = []

    for p in phases:
        data.append({
            "id": p.id,
            "phase_name": p.phase_name,
            "start_date": str(p.start_date),
            "end_date": str(p.end_date),
            "status": p.status.status_name if p.status else None,
            "progress": p.progress,
            "milestone_count": p.milestones.count()
        })

    return JsonResponse( ({
        "phases": data
    }))    

@csrf_exempt
@api_view(["POST"])
def milestone_create(request):
    """
    Create a new Milestone.

    Endpoint: milestone/create/
    Accepts JSON or form data.
    """
    try:
        body = request.data  # DRF-safe access

        milestone_name = body.get("milestone_name")
        milestone_date_str = body.get("milestone_date")
        status_id = body.get("status")
        phase_id = body.get("phase")
        description = body.get("description", "")

        # Required field validation
        if not all([milestone_name, milestone_date_str, status_id, phase_id]):
            return JsonResponse({"error": "Missing required fields"}, status=400)

        # Convert milestone_date to date object
        milestone_date = datetime.strptime(milestone_date_str, "%Y-%m-%d").date()

        # Get related objects
        status_obj = status.objects.get(id=status_id)
        phase_obj = phase.objects.get(id=phase_id)

        milestone = Milestone.objects.create(
            milestone_name=milestone_name,
            milestone_date=milestone_date,
            status=status_obj,
            phase=phase_obj,
            description=description
        )

        return JsonResponse(encode_response({
            "message": "Milestone created successfully",
            "id": milestone.id,
            "milestone_name": milestone.milestone_name,
            "status": milestone.status.status_name,
            "phase": milestone.phase.phase_name
        }), status=201)

    except status.DoesNotExist:
        return JsonResponse({"error": "Status not found"}, status=404)

    except phase.DoesNotExist:
        return JsonResponse({"error": "Phase not found"}, status=404)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@api_view(["PUT"])
def milestone_edit(request, id):
    """
    Update an existing Milestone.

    Endpoint: milestone/edit/<int:id>/
    Accepts JSON or form data.
    """
    try:
        body = request.data  # DRF-safe access

        # Get milestone
        milestone_obj = Milestone.objects.get(id=id)

        # Update milestone_name
        milestone_name = body.get("milestone_name")
        if milestone_name:
            milestone_obj.milestone_name = milestone_name

        # Update milestone_date if provided
        milestone_date_str = body.get("milestone_date")
        if milestone_date_str:
            milestone_obj.milestone_date = datetime.strptime(
                milestone_date_str, "%Y-%m-%d"
            ).date()

        # Update status if provided
        status_id = body.get("status")
        if status_id:
            milestone_obj.status = status.objects.get(id=status_id)

        # Update phase if provided
        phase_id = body.get("phase")
        if phase_id:
            milestone_obj.phase = phase.objects.get(id=phase_id)

        # Update description if provided (can be empty string)
        if "description" in body:
            milestone_obj.description = body.get("description")

        milestone_obj.save()

        return JsonResponse(encode_response({
            "message": "Milestone updated successfully",
            "id": milestone_obj.id,
            "milestone_name": milestone_obj.milestone_name,
            "status": milestone_obj.status.status_name if milestone_obj.status else None,
            "phase": milestone_obj.phase.phase_name if milestone_obj.phase else None
        }), status=200)

    except Milestone.DoesNotExist:
        return JsonResponse({"error": "Milestone not found"}, status=404)
    except status.DoesNotExist:
        return JsonResponse({"error": "Status not found"}, status=404)
    except phase.DoesNotExist:
        return JsonResponse({"error": "Phase not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
# -------------------------
# List Milestones
# -------------------------
def milestone_list(request):
    """
    Retrieve list of all Milestones.

    This API endpoint returns all milestone records
    along with their related Status and Phase.

    Endpoint:milestone/list/

    Optimization:
        - Uses select_related('status', 'phase')

    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "milestones": [
                      {
                          "id": <milestone_id>,
                          "milestone_name": <milestone_name>,
                          "milestone_date": <YYYY-MM-DD>,
                          "status": <status_name>,
                          "phase": <phase_name>,
                          "description": <description>
                      }
                  ]
              }
    """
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

    return JsonResponse( encode_response({"milestones": data}))    

@csrf_exempt
@api_view(["POST"])
def add_tracker_type(request):
    """
    Create a new Tracker Type.

    Endpoint: tracker-type/create/
    Accepts JSON or form data.
    """
    try:
        # DRF-safe access
        name = request.data.get("name")

        if not name:
            return JsonResponse({"error": "Name is required"}, status=400)

        tracker_type_obj = TrackerType.objects.create(name=name)

        return JsonResponse(encode_response({
            "id": tracker_type_obj.id,
            "name": tracker_type_obj.name,
            "message": "TrackerType created successfully"
        }), status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@api_view(["POST"])
def add_severity(request):
    """
    Create a new Severity.

    Endpoint: severity/create/
    Accepts JSON or form data.
    """
    try:
        # DRF-safe access
        name = request.data.get("name")
        level = request.data.get("level")

        if not name or level is None:
            return JsonResponse({"error": "Name and Level are required"}, status=400)

        severity_obj = Severity.objects.create(name=name, level=level)

        return JsonResponse(encode_response({
            "id": severity_obj.id,
            "name": severity_obj.name,
            "level": severity_obj.level,
            "message": "Severity created successfully"
        }), status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
@api_view(["GET"])
def list_severities(request):
    """
    Retrieve list of all Severities.

    This API endpoint returns all severity records.
    Endpoint: severity/list/
    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "severities": [
                      {
                          "id": <severity_id>,
                          "name": <severity_name>,
                          "level": <severity_level>
                      }
                  ]
              }

        405 - Only GET method allowed
    """
    severities = Severity.objects.all().values("id", "name", "level")
    # Convert QuerySet to a list
    severity_list = list(severities)
    
    return JsonResponse(({"severities": severity_list}), status=200)

@csrf_exempt
@api_view(["POST"])
def add_tracker(request):
    """
    Create a new Tracker.

    Endpoint: tracker/create/
    Method: POST
    """
    try:
        # DRF-safe access
        tracker_type_id = request.data.get("tracker_type")
        title = request.data.get("title")
        description = request.data.get("description")
        resolution_plan = request.data.get("resolution_plan")
        status_id = request.data.get("status")
        severity_id = request.data.get("severity")
        created_on = request.data.get("created_on")
        due_date = request.data.get("due_date")
        owner_id = request.data.get("owner")

        # Required field validation
        if not title or not created_on:
            return JsonResponse({"error": "Title and created_on required"}, status=400)

        tracker = Tracker.objects.create(
            tracker_type=TrackerType.objects.filter(id=tracker_type_id).first() if tracker_type_id else None,
            title=title,
            description=description,
            resolution_plan=resolution_plan,
            status=status.objects.filter(id=status_id).first() if status_id else None,
            severity=Severity.objects.filter(id=severity_id).first() if severity_id else None,
            created_on=created_on,
            due_date=due_date,
            owner=Resource.objects.filter(id=owner_id).first() if owner_id else None
        )

        return JsonResponse(
            encode_response({
                "id": tracker.id,
                "message": "Tracker created successfully"
            }),
            status=201
        )

    except Exception as error:
        return JsonResponse({"error": str(error)}, status=500)
     
@csrf_exempt
@api_view(["PUT"])
def edit_tracker(request, id):
    """
    Update an existing Tracker.

    Supports partial updates. Works with JSON, form-data, or query params.
    """
    try:
        tracker = Tracker.objects.get(id=id)

        # Update simple fields
        title = request.data.get("title")
        description = request.data.get("description")
        resolution_plan = request.data.get("resolution_plan")
        created_on = request.data.get("created_on")
        due_date = request.data.get("due_date")

        if title:
            tracker.title = title
        if description is not None:
            tracker.description = description
        if resolution_plan is not None:
            tracker.resolution_plan = resolution_plan
        if created_on:
            tracker.created_on = created_on
        if due_date:
            tracker.due_date = due_date

        # Update foreign keys
        tracker_type_id = request.data.get("tracker_type")
        status_id = request.data.get("status")
        severity_id = request.data.get("severity")
        owner_id = request.data.get("owner")

        if tracker_type_id:
            tracker.tracker_type = TrackerType.objects.filter(id=tracker_type_id).first()
        if status_id:
            tracker.status = status.objects.filter(id=status_id).first()
        if severity_id:
            tracker.severity = Severity.objects.filter(id=severity_id).first()
        if owner_id:
            tracker.owner = Resource.objects.filter(id=owner_id).first()

        tracker.save()

        return JsonResponse(
            encode_response({
                "message": "Tracker updated successfully",
                "id": tracker.id,
                "title": tracker.title
            }),
            status=200
        )

    except Tracker.DoesNotExist:
        return JsonResponse({"error": "Tracker not found"}, status=404)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
@api_view(["GET"])
def tracker_list(request):
    """
    Retrieve list of all Trackers.

    This API endpoint returns all tracker records
    along with related TrackerType, Status,
    Severity, and Owner details.
    Endpoint: tracker/list/

    Optimization:
        Uses select_related for foreign key performance.

    Request Method:
        GET

    Returns:
        200 - Success
              [
                  {
                      "id": <tracker_id>,
                      "tracker_type": <tracker_type_name>,
                      "title": <title>,
                      "description": <description>,
                      "resolution_plan": <resolution_plan>,
                      "status": <status_name>,
                      "severity": <severity_name>,
                      "created_on": <date>,
                      "due_date": <date>,
                      "owner": <owner_name>,
                      "created_at": <datetime>
                  }
              ]

        405 - Only GET method allowed
    """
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
            "created_on": str(t.created_on) if t.created_on else None,
            "due_date": str(t.due_date) if t.due_date else None,
            "owner": t.owner.name if t.owner else None,
            "created_at": str(t.created_at) if t.created_at else None
        })

    return JsonResponse(encode_response(data), safe=False)

@csrf_exempt
@api_view(["POST"])
def add_task(request):
    """
    Create multiple Tasks.

    Supports JSON, form-data, or query params.
    Endpoint: task/create/
    Method: POST
    """
    try:
        # If JSON array provided, use it
        data_list = request.data if isinstance(request.data, list) else []

        # If form-data or single object
        if not data_list:
            data_list = [request.data]

        created_task_ids = []

        for task_item in data_list:

            task_name = task_item.get("task_name") or request.POST.get("task_name")
            description = task_item.get("description") or request.POST.get("description")
            phase_id = task_item.get("phase") or request.POST.get("phase")
            milestone_id = task_item.get("milestone") or request.POST.get("milestone")
            status_id = task_item.get("status") or request.POST.get("status")
            priority_id = task_item.get("priority") or request.POST.get("priority")
            due_date = task_item.get("due_date") or request.POST.get("due_date")
            assigned_ids = task_item.get("assigned_to") or request.POST.getlist("assigned_to") or []

            if not task_name:
                return JsonResponse({"error": "task_name is required"}, status=400)

            task = Task.objects.create(
                task_name=task_name,
                description=description,
                phase=phase.objects.filter(id=phase_id).first() if phase_id else None,
                milestone=Milestone.objects.filter(id=milestone_id).first() if milestone_id else None,
                status=status.objects.filter(id=status_id).first() if status_id else None,
                priority=Severity.objects.filter(id=priority_id).first() if priority_id else None,
                due_date=due_date
            )

            # Assign ManyToMany resources
            if assigned_ids:
                resources = Resource.objects.filter(id__in=assigned_ids)
                task.assigned_to.set(resources)

            created_task_ids.append(task.id)

        return JsonResponse(
            encode_response({
                "message": "Tasks created successfully",
                "task_ids": created_task_ids
            }),
            status=201
        )

    except Exception as error:
        return JsonResponse({"error": str(error)}, status=500)
    
@csrf_exempt
@api_view(["PUT"])
def edit_task(request):
    """
    Bulk update Tasks. Accepts JSON array or form-data.
    Endpoint: tasks/edit/
    Method: PUT
    """
    try:
        # If JSON array provided
        data_list = request.data if isinstance(request.data, list) else []

        # If form-data or single object, wrap in a list
        if not data_list:
            data_list = [request.data]

        updated_task_ids = []

        for item in data_list:
            # Get task ID safely from JSON, form, or query params
            task_id = item.get("id") or request.GET.get("id") or request.POST.get("id")
            if not task_id:
                return JsonResponse({"error": "Task id is required for each task"}, status=400)

            task = Task.objects.filter(id=task_id).first()
            if not task:
                return JsonResponse({"error": f"Task with id {task_id} not found"}, status=404)

            # Update fields if provided (JSON > POST > GET)
            task.task_name = item.get("task_name") or request.POST.get("task_name") or task.task_name
            task.description = item.get("description") or request.POST.get("description") or task.description
            task.phase = phase.objects.filter(id=item.get("phase") or request.POST.get("phase")).first() if item.get("phase") or request.POST.get("phase") else task.phase
            task.milestone = Milestone.objects.filter(id=item.get("milestone") or request.POST.get("milestone")).first() if item.get("milestone") or request.POST.get("milestone") else task.milestone
            task.status = status.objects.filter(id=item.get("status") or request.POST.get("status")).first() if item.get("status") or request.POST.get("status") else task.status
            task.priority = Severity.objects.filter(id=item.get("priority") or request.POST.get("priority")).first() if item.get("priority") or request.POST.get("priority") else task.priority
            task.due_date = item.get("due_date") or request.POST.get("due_date") or task.due_date

            task.save()

            # Handle ManyToMany assignment
            assigned_ids = item.get("assigned_to") or request.POST.getlist("assigned_to") or []
            if assigned_ids:
                users = Resource.objects.filter(id__in=assigned_ids)
                task.assigned_to.set(users)

            updated_task_ids.append(task.id)

        return JsonResponse(
            ({
                "message": "Tasks updated successfully",
                "task_ids": updated_task_ids
            }),
            status=200
        )

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@api_view(["GET"])
def last_7_days_tasks(request):
    """
    Retrieve Tasks Due in the Last 7 Days.

    This API returns tasks whose due_date falls
    within the last 7 days (including today).
    Endpoint: task/last-7-days/
    Request Method:
        GET

    Filtering Logic:
        due_date between (today - 7 days) and today.

    Optimization:
        Uses select_related for foreign keys.

    Returns:
        200 - Success
              {
                  "count": <number_of_tasks>,
                  "data": [
                      {
                          "id": integer,
                          "task_name": string,
                          "description": string,
                          "phase": integer,
                          "milestone": integer,
                          "status": integer,
                          "priority": integer,
                          "due_date": date,
                          "assigned_to": [
                              {"id": integer, "name": string}
                          ]
                      }
                  ]
              }

        400 - Exception error
        405 - Invalid method
    """
    try:
        today = timezone.now().date()
        seven_days_ago = today - timedelta(days=7)

        tasks = Task.objects.filter(
            due_date__range=[seven_days_ago, today]
        ).select_related('phase', 'milestone', 'status', 'priority')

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
                "due_date": str(task.due_date) if task.due_date else None,
                "assigned_to": list(task.assigned_to.values("id", "name"))
            })

        return JsonResponse(encode_response({
            "count": tasks.count(),
            "data": task_list
        }))

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    
@api_view(["GET"])
def task_list(request):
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
                "due_date": str(t.due_date) if t.due_date else None,
                "assigned_to": assigned_users,
                "created_at": str(t.created_at) if t.created_at else None
            })

        return JsonResponse(encode_response(data), safe=False, status=200)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    
# Expense category create
@csrf_exempt
@api_view(["POST"])
def create_expense_category(request):
    """
    Create a new Expense Category.
    Accepts JSON, form-data, or query parameters.
    Endpoint: expense-category/create/
    """
    try:
        # Safely get category name from JSON, POST form, or GET
        name = request.data.get("name") or request.POST.get("name") or request.GET.get("name")

        if not name:
            return JsonResponse({"error": "Category name required"}, status=400)

        category, created = ExpenseCategory.objects.get_or_create(name=name)

        if created:
            return JsonResponse({
                "message": "Category created",
                "id": category.id
            }, status=201)
        else:
            return JsonResponse({"message": "Category already exists"}, status=400)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    
def list_expense_category(request):
    categories = ExpenseCategory.objects.all().values("id", "name")
    return JsonResponse( encode_response(list(categories), safe=False))

@csrf_exempt
@api_view(["POST"])
def create_expense(request):
    """
    Create a new Expense record.
    Accepts JSON, form-data, or query parameters.
    Endpoint: expense/create/
    """
    try:
        # Safely get fields from JSON, POST form, or GET
        item_name = request.data.get("item_name") or request.POST.get("item_name") or request.GET.get("item_name")
        cost = request.data.get("cost") or request.POST.get("cost") or request.GET.get("cost")
        category_id = request.data.get("category") or request.POST.get("category") or request.GET.get("category")
        incurred_by_id = request.data.get("incurred_by") or request.POST.get("incurred_by") or request.GET.get("incurred_by")
        reason = request.data.get("reason") or request.POST.get("reason") or request.GET.get("reason")

        if not item_name or not cost:
            return JsonResponse({"error": "item_name and cost are required"}, status=400)

        # Optional foreign keys
        category = ExpenseCategory.objects.filter(id=category_id).first() if category_id else None
        incurred_by = Resource.objects.filter(id=incurred_by_id).first() if incurred_by_id else None

        expense = Expense.objects.create(
            item_name=item_name,
            cost=cost,
            category=category,
            incurred_by=incurred_by,
            reason=reason
        )

        return JsonResponse({"message": "Expense created", "id": expense.id}, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
      
def list_expense(request):
    """
    Retrieve all Expense records.

    Includes related Category and Incurred By details.

    Optimization:
        Uses select_related for foreign keys.
    Endpoint:expense/list/
    Request Method:
        GET

    Returns:
        200 - Success
              [
                  {
                      "id": integer,
                      "item_name": string,
                      "cost": string,
                      "category": string,
                      "incurred_by": string,
                      "reason": string,
                      "created_at": datetime
                  }
              ]
    """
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

    return JsonResponse( encode_response(data, safe=False))
        
@csrf_exempt
@api_view(["POST"])
def create_product(request):
    """
    Create a new Product.
    Endpoint: product/create/
    Accepts JSON, form-data, or query parameters.
    """
    try:
        # Safe field retrieval from JSON, POST form, or GET
        product_name = request.data.get("product_name") or request.POST.get("product_name") or request.GET.get("product_name")
        quantity = request.data.get("quantity") or request.POST.get("quantity") or request.GET.get("quantity")
        status_id = request.data.get("status") or request.POST.get("status") or request.GET.get("status")
        category_id = request.data.get("category") or request.POST.get("category") or request.GET.get("category")

        if not product_name or quantity is None:
            return JsonResponse({"error": "product_name and quantity are required"}, status=400)

        # Optional ForeignKey objects
        status_obj = status.objects.filter(id=status_id).first() if status_id else None
        category = ExpenseCategory.objects.filter(id=category_id).first() if category_id else None

        product = Products.objects.create(
            product_name=product_name,
            quantity=quantity,
            status=status_obj,
            category=category
        )

        return JsonResponse({"message": "Product created", "id": product.id}, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
     
def list_product(request):
    """
    Retrieve all Products.

    Includes related Status and Category.
    Endpoint:product/list/
    Optimization:
        Uses select_related for foreign keys.

    Request Method:
        GET

    Returns:
        200 - Success
              [
                  {
                      "id": integer,
                      "product_name": string,
                      "quantity": integer,
                      "status": string,
                      "category": string
                  }
              ]
    """
    products = Products.objects.select_related("status", "category").all()

    data = []
    for product  in products:
        data.append({
            "id":product.id,
            "product_name": product.product_name,
            "quantity": product.quantity,
            "status": product.status.status_name if product.status else None,
            "category": product.category.name if product.category else None,
        })

    return JsonResponse( encode_response(data, safe=False))  
  
@csrf_exempt
@api_view(['POST'])
def create_sub_section(request):
    """
    Create a new SubSection (Sub Topic).
    Endpoint: sub-section/create/
    Request Method: POST

    Accepts:
        - JSON body: {"subtopic_name": "..."}
        - Form-data: subtopic_name=...
        - Query params: ?subtopic_name=...

    Returns:
        200 - Subtopic created
              {
                  "message": "Subtopic created",
                  "id": <subsection_id>
              }
        400 - Already exists or missing name
    """
    name = None

    # Try to get from JSON body
    try:
        data = json.loads(request.body)
        name = data.get("subtopic_name")
    except (json.JSONDecodeError, TypeError):
        pass

    # Fallback to POST form-data or GET query param
    if not name:
        name = request.POST.get("subtopic_name") or request.GET.get("subtopic_name")

    if not name:
        return JsonResponse({"error": "Sub topic name required"}, status=400)

    subsection, created = SubSection.objects.get_or_create(subtopic_name=name)

    if created:
        return JsonResponse(encode_response({"message": "Subtopic created", "id": subsection.id}))
    else:
        return JsonResponse({"message": "Subtopic already exists"}, status=400)
        
def list_sub_topic(request):
    subSectionList = SubSection.objects.all().values("id", "subtopic_name")
    return JsonResponse(encode_response(list(subSectionList), safe=False)) 

@csrf_exempt
@api_view(['POST'])
def create_course_session(request):
    """
    Create a new Course Session.
    Endpoint: course-session/create/
    Request Method: POST

    Accepts:
        - JSON body
        - Form-data
        - Query params

    Returns:
        200 - Session created
            {
                "message": "Course session created",
                "id": <session_id>
            }
        400 - Title missing
    """
    # Initialize variables
    label = title = target_date = status_id = description = sub_section_id = None
    trainee_ids = []

    # Try to get data from JSON body
    try:
        data = json.loads(request.body)
        label = data.get("label")
        title = data.get("title")
        target_date = data.get("target_date")
        status_id = data.get("status")
        description = data.get("description")
        sub_section_id = data.get("sub_section")
        trainee_ids = data.get("trainee_attendance", [])
    except (json.JSONDecodeError, TypeError):
        pass

    # Fallback to POST form-data or GET query params
    label = label or request.POST.get("label") or request.GET.get("label")
    title = title or request.POST.get("title") or request.GET.get("title")
    target_date = target_date or request.POST.get("target_date") or request.GET.get("target_date")
    status_id = status_id or request.POST.get("status") or request.GET.get("status")
    description = description or request.POST.get("description") or request.GET.get("description")
    sub_section_id = sub_section_id or request.POST.get("sub_section") or request.GET.get("sub_section")
    if not trainee_ids:
        trainee_ids = request.POST.getlist("trainee_attendance") or request.GET.getlist("trainee_attendance") or []

    # Validate required field
    if not title:
        return JsonResponse({"error": "title required"}, status=400)

    # Fetch foreign keys
    status_obj = status.objects.filter(id=status_id).first() if status_id else None
    sub_section = SubSection.objects.filter(id=sub_section_id).first() if sub_section_id else None

    # Create course session
    session = CourseSession.objects.create(
        label=label,
        title=title,
        target_date=target_date,
        status=status_obj,
        description=description,
        sub_section=sub_section
    )

    # Add ManyToMany trainees
    if trainee_ids:
        trainees = Resource.objects.filter(id__in=trainee_ids)
        session.trainee_attendance.set(trainees)

    return JsonResponse(encode_response({"message": "Course session created", "id": session.id}))

@csrf_exempt
@api_view(['PUT'])
def edit_course_session(request, session_id):
    """
    Update an existing Course Session.
    Endpoint: course-session/edit/<int:session_id>/
    Supports partial updates.
    Accepts JSON body, form-data, or query params.
    """
    try:
        # Initialize variables
        label = title = target_date = status_id = description = sub_section_id = None
        trainee_ids = []

        # Try JSON body first
        try:
            data = json.loads(request.body)
            label = data.get("label")
            title = data.get("title")
            target_date = data.get("target_date")
            status_id = data.get("status")
            description = data.get("description")
            sub_section_id = data.get("sub_section")
            trainee_ids = data.get("trainee_attendance", [])
        except (json.JSONDecodeError, TypeError):
            pass

        # Fallback to POST form-data or GET query params
        label = label or request.POST.get("label") or request.GET.get("label")
        title = title or request.POST.get("title") or request.GET.get("title")
        target_date = target_date or request.POST.get("target_date") or request.GET.get("target_date")
        status_id = status_id or request.POST.get("status") or request.GET.get("status")
        description = description or request.POST.get("description") or request.GET.get("description")
        sub_section_id = sub_section_id or request.POST.get("sub_section") or request.GET.get("sub_section")
        if not trainee_ids:
            trainee_ids = request.POST.getlist("trainee_attendance") or request.GET.getlist("trainee_attendance") or []

        # Get existing session
        session = CourseSession.objects.filter(id=session_id).first()
        if not session:
            return JsonResponse({"error": "Session not found"}, status=404)

        # Update normal fields
        if label is not None:
            session.label = label
        if title is not None:
            session.title = title
        if target_date is not None:
            session.target_date = target_date
        if description is not None:
            session.description = description

        # Update FK fields
        if status_id is not None:
            status_obj = status.objects.filter(id=status_id).first()
            session.status = status_obj

        if sub_section_id is not None:
            sub_section = SubSection.objects.filter(id=sub_section_id).first()
            session.sub_section = sub_section

        session.save()

        # Update ManyToMany field
        if trainee_ids is not None:
            trainees = Resource.objects.filter(id__in=trainee_ids)
            session.trainee_attendance.set(trainees)

        return JsonResponse({"message": "Course session updated successfully"})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)     

def list_course_session(request):
    """
    Retrieve all Course Sessions.

    Includes related Status, SubSection,
    and trainee attendance list.
    Endpoint:course-session/list/
    Optimization:
        Uses select_related and prefetch_related.

    Request Method:
        GET

    Returns:
        200 - Success
              [
                  {
                      "id": integer,
                      "label": string,
                      "title": string,
                      "target_date": date,
                      "status": string,
                      "description": string,
                      "sub_section": string,
                      "trainee_attendance": [string]
                  }
              ]
    """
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

    return JsonResponse( encode_response(data, safe=False))

@api_view(['POST'])
def category_add(request):
    """
    Create a new Category.
    Works with JSON, form-data, or query params.
    Endpoint: category/add/
    """
    try:
        # request.data works for JSON, form-data, or query params
        category_name = request.data.get("category_name")

        if not category_name:
            return JsonResponse({"error": "Category name required"}, status=400)

        category = Category.objects.create(category_name=category_name)

        return JsonResponse({
            "message": "Category added successfully",
            "id": category.id
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@api_view(['POST'])
def feedback_add(request):
    """
    Create a new Client Feedback entry.
    Works with JSON, form-data, or query params.
    """
    try:
        data = request.data
        files = request.FILES

        # Validate required fields
        feedback_date = data.get("feedback_date")
        client_name = data.get("client_name")
        category_id = data.get("category")

        if not feedback_date:
            return JsonResponse({"error": "feedback_date is required"}, status=400)
        if not client_name:
            return JsonResponse({"error": "client_name is required"}, status=400)
        if not category_id:
            return JsonResponse({"error": "category is required"}, status=400)

        # Get Category
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            return JsonResponse({"error": "Invalid category ID"}, status=404)

        # Get Milestone (optional)
        milestone = None
        milestone_id = data.get("milestone")
        if milestone_id:
            try:
                milestone = Milestone.objects.get(id=milestone_id)
            except Milestone.DoesNotExist:
                return JsonResponse({"error": "Invalid milestone ID"}, status=404)

        # Create Feedback
        feedback = ClientFeedback.objects.create(
            feedback_date=feedback_date,
            client_name=client_name,
            category=category,
            short_note=data.get("short_note"),
            applies_to_full_project=str(data.get("applies_to_full_project")).lower() == "true",
            milestone=milestone,
            proof=files.get("proof") if files else None
        )

        return JsonResponse({
            "message": "Feedback added successfully",
            "id": feedback.id
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
      
@api_view(["GET"])
def feedback_list(request):
    """
    Retrieve list of all Client Feedback entries.

    This API endpoint returns all feedback records
    ordered by latest first. Related Category and Milestone
    data are fetched using select_related for optimized queries.
    
    Endpoint: feedback/list/
    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "success": True,
                  "data": [
                      {
                          "id": <feedback_id>,
                          "feedback_date": <date>,
                          "client_name": <client_name>,
                          "category": <category_name>,
                          "short_note": <short_note>,
                          "applies_to_full_project": <boolean>,
                          "milestone": <milestone_name>,
                          "proof": <file_url>
                      }
                  ]
              }

        405 - If request method is not GET
        Error message - If exception occurs
    """
    try:
        feedbacks = ClientFeedback.objects.select_related(
            "category", "milestone"
        ).all().order_by("-id")

        data = []
        for f in feedbacks:
            data.append({
                "id": f.id,
                "feedback_date": str(f.feedback_date),  # convert date to string
                "client_name": f.client_name,
                "category": f.category.category_name if f.category else None,
                "short_note": f.short_note,
                "applies_to_full_project": f.applies_to_full_project,
                "milestone": f.milestone.milestone_name if f.milestone else None,
                "proof": f.proof.url if f.proof else None,
            })

        return JsonResponse(encode_response({
            "success": True,
            "data": data
        }))

    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })
    
    
@csrf_exempt
@api_view(['PUT'])
def feedback_edit(request, id):
    """
    Update an existing Client Feedback entry.
    Works with JSON, form-data, or query params.
    """
    try:
        # Get existing feedback
        try:
            feedback = ClientFeedback.objects.get(id=id)
        except ClientFeedback.DoesNotExist:
            return JsonResponse({"error": "Feedback not found"}, status=404)

        data = request.data  # DRF automatically handles JSON, form-data, or query params
        files = request.FILES

        # Update fields if provided
        if data.get("feedback_date"):
            feedback.feedback_date = data.get("feedback_date")

        if data.get("client_name"):
            feedback.client_name = data.get("client_name")

        if data.get("category"):
            try:
                category = Category.objects.get(id=data.get("category"))
                feedback.category = category
            except Category.DoesNotExist:
                return JsonResponse({"error": "Invalid category ID"}, status=404)

        if "milestone" in data:
            milestone_id = data.get("milestone")
            if milestone_id:
                try:
                    milestone = Milestone.objects.get(id=milestone_id)
                    feedback.milestone = milestone
                except Milestone.DoesNotExist:
                    return JsonResponse({"error": "Invalid milestone ID"}, status=404)
            else:
                feedback.milestone = None

        if data.get("short_note") is not None:
            feedback.short_note = data.get("short_note")

        if data.get("applies_to_full_project") is not None:
            feedback.applies_to_full_project = str(
                data.get("applies_to_full_project")
            ).lower() == "true"

        if files.get("proof"):
            feedback.proof = files.get("proof")

        feedback.save()

        return JsonResponse({
            "message": "Feedback updated successfully",
            "id": feedback.id
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    
@csrf_exempt
def event_type_add(request):
    """
    Create a new Event Type.

    This API endpoint accepts a POST request and creates
    a new EventType record. Supports both JSON
    (application/json) and form-data input.

    Endpoint:event-type/add/

    Required Fields:
        name : string

    Optional Fields:
        description : string (if model contains this field)
    
    {
    "name": "Workshop"
    }    

    Request Method:
        POST

    Returns:
        200 - Event Type added successfully
              {
                  "message": "Event Type added successfully",
                  "id": <event_type_id>
              }

        405 - If request method is not POST
        Error message - If validation fails or exception occurs
    """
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

        return JsonResponse( encode_response({
            "message": "Event Type added successfully",
            "id": event_type.id
        }))

    except Exception as e:
        return JsonResponse({"error": str(e)})

@api_view(["GET"])
def event_type_list(request):
    """
    Retrieve list of all Event Types.

    This API endpoint returns all EventType records
    ordered by latest first.
    Endpoint: event-type/list/
    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "success": True,
                  "data": [
                      {
                          "id": <event_type_id>,
                          "name": <event_type_name>
                      }
                  ]
              }

        405 - If request method is not GET
        Error message - If exception occurs
    """
    try:
        event_types = EventType.objects.all().order_by("-id")

        data = []
        for e in event_types:
            data.append({
                "id": e.id,
                "name": e.name
            })

        return JsonResponse(encode_response({
            "success": True,
            "data": data
        }))

    except Exception as e:
        return JsonResponse({"error": str(e)})
    
@csrf_exempt
@api_view(['PUT'])
def event_type_update(request, id):
    try:
        try:
            event_type = EventType.objects.get(id=id)
        except EventType.DoesNotExist:
            return JsonResponse({"error": "Event Type not found"}, status=404)

        # Get values safely from POST or GET
        name = request.POST.get("name") or request.GET.get("name")
        description = request.POST.get("description") or request.GET.get("description")

        # Update fields if provided
        if name:
            event_type.name = name

        if description is not None:
            event_type.description = description

        event_type.save()

        return JsonResponse({
            "message": "Event Type updated successfully"
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    
@csrf_exempt
@api_view(['POST'])
def event_add(request):
    """
    Create a new Event.
    Endpoint: event/add/
    """

    try:
        data = request.data

        title = data.get("title")
        event_datetime = data.get("event_datetime")
        event_type_id = data.get("event_type")
        description = data.get("description")

        if not title:
            return JsonResponse({"error": "title is required"}, status=400)

        if not event_datetime:
            return JsonResponse({"error": "event_datetime is required"}, status=400)

        if not event_type_id:
            return JsonResponse({"error": "event_type is required"}, status=400)

        try:
            event_type = EventType.objects.get(id=event_type_id)
        except EventType.DoesNotExist:
            return JsonResponse({"error": "Invalid event_type ID"}, status=400)

        event = Event.objects.create(
            title=title,
            event_datetime=event_datetime,
            event_type=event_type,
            description=description
        )

        return JsonResponse({
            "message": "Event added successfully",
            "id": event.id
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
        
@api_view(["GET"])
def event_list(request):
    """
    Retrieve list of all Events.

    This API endpoint returns all events ordered by latest
    event_datetime first. EventType is fetched using select_related
    for optimized query performance.

    Endpoint: event/list/

    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "success": True,
                  "data": [
                      {
                          "id": <event_id>,
                          "title": <title>,
                          "event_type": <event_type_name>,
                          "event_datetime": <datetime>,
                          "description": <description>
                      }
                  ]
              }

        405 - If request method is not GET
        Error message - If exception occurs
    """
    try:
        events = Event.objects.select_related("event_type").all().order_by("-event_datetime")
        data = []

        for e in events:
            data.append({
                "id": e.id,
                "title": e.title,
                "event_type": e.event_type.name if e.event_type else None,
                "event_datetime": str(e.event_datetime),  # convert datetime to string
                "description": e.description
            })

        return JsonResponse(({
            "success": True,
            "data": data
        }))

    except Exception as e:
        return JsonResponse({"error": str(e)})

@csrf_exempt
@api_view(['PUT'])
def event_update(request, id):
    """
    Update an existing Event.
    Endpoint: event/update/<int:id>/
    Accepts form-data or query params.
    """

    try:
        try:
            event = Event.objects.get(id=id)
        except Event.DoesNotExist:
            return JsonResponse({"error": "Event not found"}, status=404)

        # Get values safely from POST or GET
        title = request.POST.get("title") or request.GET.get("title")
        event_datetime = request.POST.get("event_datetime") or request.GET.get("event_datetime")
        description = request.POST.get("description") or request.GET.get("description")
        event_type_id = request.POST.get("event_type") or request.GET.get("event_type")

        # Update fields if provided
        if title:
            event.title = title

        if event_datetime:
            event.event_datetime = event_datetime

        if description is not None:
            event.description = description

        if event_type_id:
            try:
                event_type = EventType.objects.get(id=event_type_id)
                event.event_type = event_type
            except EventType.DoesNotExist:
                return JsonResponse({"error": "Invalid event_type ID"}, status=400)

        event.save()

        return JsonResponse({
            "message": "Event updated successfully",
            "id": event.id
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@api_view(['POST'])
def document_category_add(request):
    """
    Create a new Document Category.
    Accepts POST form-data or GET query params.
    """
    try:
        # Get category name from POST or GET
        name = request.POST.get("name") or request.GET.get("name")

        if not name:
            return JsonResponse(
                encode_response({"error": "Category name is required"}),
                status=400
            )

        # Create category
        category = DocumentCategory.objects.create(name=name)

        response_data = {
            "message": "Document Category created successfully",
            "id": category.id,
            "name": category.name
        }

        return JsonResponse(
            encode_response(response_data),
            status=201
        )

    except Exception as e:
        return JsonResponse(
            encode_response({"error": str(e)}),
            status=400
        )
    
@api_view(["GET"])
def document_category_list(request):
    """
    Retrieve list of all Document Categories.

    This API endpoint returns all document categories
    ordered by latest first.
    Endpoint:document-category/list/

    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "message": "Document Category List",
                  "data": [
                      {
                          "id": <category_id>,
                          "name": <category_name>
                      }
                  ]
              }

        400 - Exception error
    """
    try:
        categories = DocumentCategory.objects.all().order_by("-id")

        data = []
        for category in categories:
            data.append({
                "id": category.id,
                "name": category.name
            })

        return JsonResponse(encode_response({
            "message": "Document Category List",
            "data": data
        }), safe=False)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    
@csrf_exempt
@api_view(['POST'])
def document_add(request):
    """
    Upload a new Document.
    Accepts POST form-data (multipart/form-data) with optional category.
    """
    try:
        # Get data from POST form-data or GET query params
        title = request.POST.get("title") or request.GET.get("title")
        category_id = request.POST.get("category") or request.GET.get("category")
        file = request.FILES.get("file")

        # Validate required fields
        if not title:
            return JsonResponse({"error": "Title is required"}, status=400)
        if not file:
            return JsonResponse({"error": "File is required"}, status=400)

        # Fetch category if provided
        category = None
        if category_id:
            try:
                category = DocumentCategory.objects.get(id=category_id)
            except DocumentCategory.DoesNotExist:
                return JsonResponse({"error": "Category not found"}, status=404)

        # Create Document
        document = Document.objects.create(
            title=title,
            category=category,
            file=file
        )

        # Return response with ISO formatted datetime
        return JsonResponse(encode_response({
            "message": "Document uploaded successfully",
            "id": document.id,
            "title": document.title,
            "category": document.category.name if document.category else None,
            "file": document.file.url,
            "uploaded_at": document.uploaded_at.isoformat()
        }), status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    
@api_view(["GET"])
def document_list(request):
    """
    Retrieve list of all Documents.

    This API endpoint returns all documents ordered by latest first.
    Category data is fetched using select_related for optimization.

    Endpoint:document/list/

    Request Method:
        GET

    Returns:
        200 - Success
              {
                  "message": "Document List",
                  "data": [
                      {
                          "id": <document_id>,
                          "title": <title>,
                          "category": <category_name or null>,
                          "file": <file_url>,
                          "uploaded_at": <timestamp>,
                          "updated_at": <timestamp>
                      }
                  ]
              }

        400 - Exception error
        405 - Invalid request method
    """
    try:
        documents = Document.objects.select_related("category").all().order_by("-id")

        data = []
        for doc in documents:
            data.append({
                "id": doc.id,
                "title": doc.title,
                "category": doc.category.name if doc.category else None,
                "file": doc.file.url if doc.file else None,
                "uploaded_at": doc.uploaded_at.isoformat() if doc.uploaded_at else None,
                "updated_at": doc.updated_at.isoformat() if doc.updated_at else None,
            })

        return JsonResponse(encode_response({
            "message": "Document List",
            "data": data
        }), safe=False)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


@csrf_exempt
@api_view(['PUT'])
def document_update(request, pk):
    """
    Update an existing Document.

    Endpoint: document/update/<int:pk>/
    Accepts multipart/form-data.
    """
    try:
        document = Document.objects.get(id=pk)

        # Get fields from POST form-data or GET query params
        title = request.POST.get("title") or request.GET.get("title")
        category_id = request.POST.get("category") or request.GET.get("category")
        file = request.FILES.get("file")

        # Update fields
        if title:
            document.title = title

        if category_id:
            try:
                category = DocumentCategory.objects.get(id=category_id)
                document.category = category
            except DocumentCategory.DoesNotExist:
                return JsonResponse({"error": "Category not found"}, status=404)

        if file:
            document.file = file

        document.save()

        return JsonResponse({
            "message": "Document updated successfully",
            "id": document.id,
            "title": document.title,
            "category": document.category.name if document.category else None,
            "file": document.file.url if document.file else None,
            "updated_at": document.updated_at.isoformat()  # convert datetime to string
        })

    except Document.DoesNotExist:
        return JsonResponse({"error": "Document not found"}, status=404)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    
@api_view(["POST"])
def add_project(request):
    """
    Create a new Project.
    Accepts JSON, form-data, or query parameters.
    """
    try:
        # Safely get project name from JSON, form-data, or GET
        project_name = request.data.get("name") or request.POST.get("name") or request.GET.get("name")

        if not project_name:
            return JsonResponse({"error": "Project name is required."}, status=400)

        project = Project.objects.create(name=project_name)

        return JsonResponse({
            "message": "Project added successfully",
            "project": {
                "id": project.id,
                "name": project.name
            }
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@api_view(["POST"])
def add_difficulty_status(request):
    """
    Create a new DifficultyStatus.
    Handles JSON, POST form-data, or GET parameters.
    """
    try:
        # request.data works with JSON, form-data, or query params
        name = request.data.get("name") or request.GET.get("name")

        if not name:
            return JsonResponse({"error": "Name field is required."}, status=400)

        difficulty_status = DifficultyStatus.objects.create(name=name)

        return JsonResponse({
            "message": "DifficultyStatus added successfully",
            "difficulty_status": {
                "id": difficulty_status.id,
                "name": difficulty_status.name
            }
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

#There is no update form in the UI

@api_view(["POST"])
def create_update(request):
    """
    Create a new DailyUpdate safely.
    Handles JSON, POST form data, or GET parameters.
    """

    try:
        # request.data works with JSON, form-data, or query params
        data = request.data

        project_id = data.get("project_id")
        difficulty_id = data.get("difficulty_id")
        status_id = data.get("status_id")
        skip = data.get("skip", False)
        update_details = data.get("update_details")
        hours = data.get("hours")

        # Validate required fields
        if not project_id or not difficulty_id or not status_id or update_details is None or hours is None:
            return JsonResponse({"error": "Missing required fields"}, status=400)

        project = get_object_or_404(Project, id=project_id)
        difficulty = get_object_or_404(DifficultyStatus, id=difficulty_id)
        status_obj = get_object_or_404(status, id=status_id)

        update = DailyUpdate.objects.create(
            project=project,
            status=status_obj,
            difficultyStatus=difficulty,
            skip=skip,
            update_details=update_details,
            hours=hours
        )

        return JsonResponse({
            "message": "Update created successfully",
            "id": update.id
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


# ===============================
# GET ALL UPDATES
# ===============================
def get_updates(request):
    updates = DailyUpdate.objects.select_related("project", "status", "difficultyStatus").all().order_by("-created_at")

    data = []

    for u in updates:
        data.append({
            "id": u.id,
            "project": u.project.name if u.project else None,
            "status": u.status.status_name if u.status else None,
            "skip": u.skip,
            "update_details": u.update_details,
            "hours": u.hours,
            "difficulty": u.difficultyStatus.name if u.difficultyStatus else None,
            "date": u.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return JsonResponse(data, safe=False)


# ===============================
# GET SINGLE UPDATE
# ===============================
def get_update(request, id):

    try:

        u = DailyUpdate.objects.get(id=id)

        data = {
            "id": u.id,
            "project": u.project.name,
            "status": u.status,
            "skip": u.skip,
            "update_details": u.update_details,
            "hours": u.hours,
            "difficulty": u.difficulty.name if u.difficulty else None,
            "date": u.created_at
        }

        return JsonResponse(data)

    except DailyUpdate.DoesNotExist:

        return JsonResponse({"error": "Update not found"})


# ===============================
# UPDATE
# ===============================


@api_view(["POST"])
def create_project_update(request):
    """
    Create a new project update.

    Endpoint: project-update/create/
    Method: POST

    Handles JSON, POST form-data, or GET parameters.
    """
    try:
        # Safely read JSON body
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            data = {}

        # Fallback to POST form data or GET params
        project_id = data.get("project_id") or request.POST.get("project_id") or request.GET.get("project_id")
        member_id = data.get("member_id") or request.POST.get("member_id") or request.GET.get("member_id")
        task_update_details = data.get("task_update_details") or request.POST.get("task_update_details") or request.GET.get("task_update_details")
        overall_summary = data.get("overall_summary") or request.POST.get("overall_summary") or request.GET.get("overall_summary", "")

        if not project_id or not task_update_details:
            return JsonResponse({"status": "error", "message": "project_id and task_update_details are required"}, status=400)

        project = get_object_or_404(Project, id=project_id)
        member = Resource.objects.filter(id=member_id).first()  # Optional

        project_update = SubordinateProjectUpdate.objects.create(
            project=project,
            member=member,
            task_update_details=task_update_details,
            overall_summary=overall_summary
        )

        return JsonResponse({
            "status": "success",
            "id": project_update.id,
            "project": project_update.project.name,
            "member": project_update.member.name if project_update.member else None,
            "task_update_details": project_update.task_update_details,
            "overall_summary": project_update.overall_summary,
        })

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


# -----------------------------
# List Project Updates
# -----------------------------
def list_project_updates(request):
    updates = SubordinateProjectUpdate.objects.select_related("project", "member").all().order_by("-created_at")
    data = []

    for update in updates:
        data.append({
            "id": update.id,
            "project": update.project.name,
            "member": update.member.name if update.member else None,
            "task_update_details": update.task_update_details,
            "overall_summary": update.overall_summary,
            "created_at": update.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return JsonResponse(data, safe=False)