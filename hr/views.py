from django.http import JsonResponse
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
                encode_response({
                    "resouces": data,
                }),
                status=201
            )


@csrf_exempt
def resource_create(request):
    """
    Create a new Resource object.

    This API endpoint accepts a POST request with JSON data and creates
    a new Resource entry in the database.
    Endpoint:'resources/create/',

    Expected JSON Payload:
       {
        "name": "John Doe",
        "department": 1,
        "role": 1,
        "designation": 1
        }

    Request Method:
        POST

    Returns:
        201 - If resource is created successfully
              {
                  "message": "Resource created successfully",
                  "id": <created_resource_id>
              }

        400 - If request method is not POST
              {
                  "error": "Invalid request method"
              }
    """
    if request.method == "POST":
        try:
            body = json.loads(request.body)

            resource = Resource.objects.create(
                name=body.get("name"),
                department=departments.objects.filter(
                    id=body.get("department")
                ).first(),
                role=user_roles.objects.filter(
                    id=body.get("role")
                ).first(),
                designation=designation.objects.filter(
                    id=body.get("designation")
                ).first(),
            )

            return JsonResponse(
                encode_response({
                    "message": "Resource created successfully",
                    "id": resource.id
                }),
                status=201
            )

        except json.JSONDecodeError:
            return JsonResponse(
                encode_response({
                    "status": "error",
                    "error": "Invalid JSON"
                }),
                status=400
            )

        except Exception as e:
            return JsonResponse(
                encode_response({
                    "status": "error",
                    "error": str(e)
                }),
                status=400
            )

    return JsonResponse(
        encode_response({
            "status": "error",
            "error": "Invalid request method"
        }),
        status=405
    )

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


@csrf_exempt
def department_create(request):
    """
    Create a new Department.

    This API endpoint accepts a POST request with JSON data
    and creates a new department record in the database.
    Endpoint:departments/create/
    Expected JSON Payload:
        {
            "department": "Department Name"
        }

    Request Method:
        POST

    Returns:
        201 - Department created successfully
              {
                  "id": <department_id>,
                  "message": "Department created"
              }

        400 - Invalid request method or missing data
    """
    
    if request.method == "POST":
        try:
            body = json.loads(request.body)

            dept_name = body.get("department")

            if not dept_name:
                return JsonResponse(
                   ({"error": "Department name is required"}),
                    status=400
                )

            dept = departments.objects.create(department=dept_name)

            return JsonResponse(
                encode_response({
                    "id": dept.id,
                    "message": "Department created successfully"
                }),
                status=201
            )

        except json.JSONDecodeError:
            return JsonResponse(
                ({"error": "Invalid JSON format"}),
                status=400
            )

        except Exception as e:
            return JsonResponse(
               ({"error": str(e)}),
                status=500
            )

    return JsonResponse(
        ({"error": "Invalid request method"}),
        status=405
    )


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
def role_create(request):
    """
    Create a new User Role.

    This API endpoint accepts a POST request with JSON data
    and creates a new role record in the database.
    Endpoint:roles/create/
    Expected JSON Payload:
        {
            "role": "Role Name"
        }

    Request Method:
        POST

    Returns:
        201 - Role created successfully
              {
                  "id": <role_id>,
                  "message": "Role created"
              }

        400 - Invalid request method or missing data
    """
    if request.method == 'POST':
        body = json.loads(request.body)
        role = user_roles.objects.create(role=body.get('role'))
        return JsonResponse( encode_response({'id': role.id, 'message': 'Role created'}), status=201)

    return JsonResponse({'error': 'Invalid request method'}, status=400)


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
def designation_create(request):
    """
    Create a new Designation.

    This API endpoint accepts a POST request with JSON data and creates
    a new designation associated with a department.
    Endpoint:designations/create/
    
    Expected JSON Payload:
        {
            "designation": "Designation Name",
            "department": <department_id>
        }
    JSON:
    {
    "designation": "Senior Developer",
    "department": 1
    }


    Request Method:
        POST

    Returns:
        201 - Designation created successfully
              {
                  "message": "Designation created successfully",
                  "id": <designation_id>,
                  "designation": <designation_name>,
                  "department": <department_name>
              }

        404 - If department not found
        400 - Validation error or exception
        405 - Invalid request method
    """
    if request.method == "POST":
        try:
            body = json.loads(request.body)

            dept = departments.objects.get(id=body.get("department"))

            des = designation.objects.create(
                designation=body.get("designation"),
                department=dept
            )

            return JsonResponse( encode_response({
                "message": "Designation created successfully",
                "id": des.id,
                "designation": des.designation,
                "department": des.department.department
            }), status=201)

        except departments.DoesNotExist:
            return JsonResponse({"error": "Department not found"}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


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
def meeting_create(request):
    """
    Create a new Meeting.

    This API endpoint accepts a POST request with JSON data,
    creates a new meeting_minutes record, and assigns participants.

    Endpoint:meetings/create/
    Expected JSON Payload:
        {
            "meeting_name": "Meeting Name",
            "meeting_date": "YYYY-MM-DD",
            "start_time": "HH:MM",
            "end_time": "HH:MM",
            "medium": "In-person/Online",
            "meeting_room": <room_id>,  # optional
            "participants": [<resource_id>, ...]  # optional
        }
    JSON:
    {
    "meeting_name": "Project Kickoff3",
    "meeting_date": "2026-02-22",
    "start_time": "10:00:00",
    "end_time": "11:30:00",
    "medium": "Online",
    "meeting_room": 1,
    "participants": [1]
    }
    Request Method:
        POST

    Returns:
        201 - Meeting created successfully
              {
                  "message": "Meeting created successfully",
                  "id": <meeting_id>,
                  "meeting_name": <meeting_name>,
                  "meeting_room": <room_name or None>,
                  "participants": [<resource_id>, ...]
              }

        404 - If meeting room not found
        400 - Validation error or exception
        405 - Invalid request method
    """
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

            return JsonResponse( encode_response({
            "message": "Meeting created successfully",
            "id": meeting.id,
            "meeting_name": meeting.meeting_name,
            "meeting_room": room.room_name if room else None,
            "participants": [p.id for p in participants]
            }), status=201)

        except meeting_room.DoesNotExist:
            return encode_response({"error": "Meeting room not found"}, status=404)
        except json.JSONDecodeError:
            return JsonResponse( encode_response({"error": "Invalid JSON"}), status=400)
        except Exception as e:
            return JsonResponse( encode_response({"error": str(e)}), status=400)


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
def status_create(request):
    """
    Create a new Status.

    This API endpoint accepts a POST request with JSON data and creates
    a new status record in the database.
    Endpoint:status/create/
    Required Fields:
        status_name : string
        status_type : string (e.g., "Pending", "Completed", etc.)

    Request Method:
        POST
    JSON:
    {
        "status_name": "Scheduled",
        "status_type": "Course"
    }
        

    Returns:
        201 - Status created successfully
              {
                  "message": "Status created successfully",
                  "id": <status_id>,
                  "status_name": <status_name>,
                  "status_type": <status_type>
              }

        400 - Validation error or exception
        405 - Invalid request method
    """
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

            return JsonResponse(
                 encode_response({
                "message": "Status created successfully",
                "id": new_status.id,
                "status_name": new_status.status_name,
                "status_type": new_status.status_type,
            }), status=201)

        except Exception as e:
            return JsonResponse( encode_response({ "error": str(e)}), status=400)

        return JsonResponse(encode_response({"error": "Invalid request method"}), status=405)

def status_list(request):
    """
    Retrieve list of all Status records.

    This API endpoint returns all statuses in the database.
    Endpoint:status/list/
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
            return JsonResponse( encode_response(data, safe=False, status=200)) 
        except Exception as e:
            return JsonResponse({"error":str(e)},status=405)    
    return JsonResponse({"error": "Invalid request method"}, status=405)           



@csrf_exempt
def phase_create(request):
    """
    Create a new Phase.

    This API endpoint accepts a POST request with JSON data
    and creates a new phase record.
    Endpoint:phases/create/
    Date Format:
        start_date and end_date must be in MM/DD/YYYY format.

    Required Fields:
        phase_name : string
        start_date : string (MM/DD/YYYY)
        end_date   : string (MM/DD/YYYY)
        status     : integer (Status ID)
   
    Optional Fields:
        progress   : integer (default = 0)

    Validation:
        - End date cannot be earlier than start date.
        - Status ID must exist.
    JSON:
    {
    "phase_name": "Development",
    "start_date": "05/18/2026",
    "end_date": "07/10/2026",
    "status": 1,
    "progress": 0
    }

    Request Method:
        POST

    Returns:
        201 - Phase created successfully
              {
                  "message": "Phase created successfully",
                  "id": <phase_id>,
                  "phase_name": <phase_name>,
                  "status": <status_name>,
                  "progress": <progress>
              }

        404 - If status not found
        400 - Validation error or exception
        405 - Invalid request method
    """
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

            return JsonResponse( encode_response({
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

    return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
def phase_edit(request, id):
    """
    Update an existing Phase.

    This API endpoint updates a phase record by its ID.
    Accepts JSON input and supports partial updates.
    Endpoint:phase/edit/<int:id>/
    URL Parameter:
        id : integer (Phase ID)

    Optional Fields:
        phase_name : string
        start_date : string (MM/DD/YYYY)
        end_date   : string (MM/DD/YYYY)
        status     : integer (Status ID)
        progress   : integer

    Validation:
        - End date cannot be earlier than start date.
        - Status ID must exist.

    Request Method:
        PUT
    JSON:
    {
        "phase_name": "Planning Phase Updated",
        "start_date": "02/20/2026",
        "end_date": "03/10/2026",
        "status": 2,
        "progress": 40
    }
    Returns:
        200 - Phase updated successfully
              {
                  "message": "Phase updated successfully",
                  "id": <phase_id>,
                  "phase_name": <phase_name>,
                  "status": <status_name>,
                  "progress": <progress>
              }

        404 - If phase or status not found
        400 - Validation error or exception
        405 - Invalid request method
    """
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

            return JsonResponse( encode_response({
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

    return JsonResponse({"error": "Invalid request method"}, status=405)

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
            "status": p.status.status if p.status else None,
            "progress": p.progress,
            "milestone_count": p.milestones.count()
        })

    return JsonResponse( encode_response({
        "phases": data
    }))    

@csrf_exempt
def milestone_create(request):
    """
    Create a new Milestone.

    This API endpoint accepts a POST request with JSON data
    and creates a new milestone associated with a Phase and Status.
    
    Endpoint:milestone/create/
    Date Format:
        milestone_date must be in YYYY-MM-DD format.

    Required Fields:
        milestone_name : string
        milestone_date : string (YYYY-MM-DD)
        status         : integer (Status ID)
        phase          : integer (Phase ID)

    Optional Fields:
        description    : string

    Validation:
        - Status ID must exist.
        - Phase ID must exist.

    Request Method:
        POST
    JSON:
    {
    "milestone_name": "Architecture Blueprint",
    "milestone_date": "2026-03-02",
    "status": 1,
    "phase": 1,
    "description": "Finalize all functional requirements"
    }

    Returns:
        201 - Milestone created successfully
              {
                  "message": "Milestone created successfully",
                  "id": <milestone_id>,
                  "milestone_name": <milestone_name>,
                  "status": <status_name>,
                  "phase": <phase_name>
              }

        404 - If status or phase not found
        400 - Validation error or exception
        405 - Invalid request method
    """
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

            return JsonResponse( encode_response({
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

    return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
def milestone_edit(request, id):
    """
    Update an existing Milestone.

    This API endpoint updates a milestone record by its ID.
    Accepts JSON input and supports partial updates.

    Endpoint:milestone/edit/<int:id>/
    URL Parameter:
        id : integer (Milestone ID)

    Optional Fields:
        milestone_name : string
        milestone_date : string (YYYY-MM-DD)
        status         : integer (Status ID)
        phase          : integer (Phase ID)
        description    : string

    Validation:
        - Status ID must exist (if provided).
        - Phase ID must exist (if provided).

    Request Method:
        PUT
    JSON:
    {
        "milestone_name": "Updated UI Design",
        "milestone_date": "2026-03-10",
        "status": 2,
        "phase": 1,
        "description": "Updated milestone description"
    }
    Returns:
        200 - Milestone updated successfully
              {
                  "message": "Milestone updated successfully",
                  "id": <milestone_id>,
                  "milestone_name": <milestone_name>,
                  "status": <status_name>,
                  "phase": <phase_name>
              }

        404 - If milestone, status, or phase not found
        400 - Validation error or exception
        405 - Invalid request method
    """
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

            return JsonResponse( encode_response({
                "message": "Milestone updated successfully",
                "id": milestone.id,
                "milestone_name": milestone.milestone_name,
                "status": milestone.status.status_name if milestone.status else None,
                "phase": milestone.phase.phase_name if milestone.phase else None
            }), status=200)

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
def add_tracker_type(request):
    """
    Create a new Tracker Type.

    This API endpoint creates a new TrackerType record.
    Endpoint:tracker-type/create/
    Required Fields (JSON):
        name : string

    Request Method:
        POST
    JSON:
    {
        "tracker_type": 1,
        "title": "Api Change2",
        "description": " API rate limiting might bottleneck sync2.",
        "resolution_plan": "Fix authentication logic2",
        "status": 1,
        "severity": 1,
        "created_on": "2026-02-19",
        "due_date": "2026-02-25",
        "owner": 1
    }
    Returns:
        201 - TrackerType created successfully
              {
                  "id": <tracker_type_id>,
                  "name": <tracker_type_name>,
                  "message": "TrackerType created successfully"
              }

        400 - Missing name or invalid JSON
        405 - Only POST method allowed
    """
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            name = data.get("name")

            if not name:
                return JsonResponse({"error": "Name is required"}, status=400)

            tracker_type = TrackerType.objects.create(name=name)

            return JsonResponse( encode_response({
                "id": tracker_type.id,
                "name": tracker_type.name,
                "message": "TrackerType created successfully"
            }), status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)   


@csrf_exempt
def add_severity(request):
    """
    Create a new Severity.

    This API endpoint creates a severity level
    used in the Tracker module.

    Required Fields (JSON):
        name  : string
        level : integer
    
    Endpoint:severity/create/
    Request Method:
        POST
    JSON:
    {
        "name": "Low",
        "level": 1
    }

    Returns:
        201 - Severity created successfully
              {
                  "id": <severity_id>,
                  "name": <severity_name>,
                  "level": <severity_level>,
                  "message": "Severity created successfully"
              }

        400 - Missing fields or invalid JSON
        405 - Only POST method allowed
    """
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            name = data.get("name")
            level = data.get("level")

            if not name or level is None:
                return JsonResponse({"error": "Name and Level are required"}, status=400)

            severity = Severity.objects.create(name=name, level=level)

            return JsonResponse( encode_response({
                "id": severity.id,
                "name": severity.name,
                "level": severity.level,
                "message": "Severity created successfully"
            }), status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)

def list_severities(request):
    """
    Retrieve list of all Severities.

    This API endpoint returns all severity records.
    Endpoint:severity/list/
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
    if request.method == "GET":
        severities = Severity.objects.all().values("id", "name", "level")
        # Convert QuerySet to a list
        severity_list = list(severities)
        return JsonResponse( encode_response({"severities": severity_list}), status=200)
    
    return JsonResponse({"error": "Only GET method allowed"}, status=405)

@csrf_exempt
def add_tracker(request):
    """
    Create a new Tracker.

    This API endpoint creates a tracker entry
    such as Issue, Risk, Bug, or Task.

    Endpoint:tracker/create/

    Required Fields (JSON):
        title       : string
        created_on  : date (YYYY-MM-DD)

    Optional Fields:
        tracker_type    : integer (TrackerType ID)
        description     : string
        resolution_plan : string
        status          : integer (Status ID)
        severity        : integer (Severity ID)
        due_date        : date (YYYY-MM-DD)
        owner           : integer (Resource ID)

    Request Method:
        POST
    JSON:
    {
        "tracker_type": 1,
        "title": "Api Change2",
        "description": " API rate limiting might bottleneck sync2.",
        "resolution_plan": "Fix authentication logic2",
        "status": 1,
        "severity": 1,
        "created_on": "2026-02-19",
        "due_date": "2026-02-25",
        "owner": 1
    }
    Returns:
        201 - Tracker created successfully
              {
                  "id": <tracker_id>,
                  "message": "Tracker created successfully"
              }

        400 - Missing required fields or invalid JSON
        405 - Only POST method allowed
    """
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

            return JsonResponse( encode_response({
                "id": tracker.id,
                "message": "Tracker created successfully"
            }), status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)

@csrf_exempt
def edit_tracker(request, id):
    """
    Update an existing Tracker.

    This API endpoint updates a tracker by its ID.
    Supports partial updates.
    Endpoint:tracker/edit/<int:id>/
    URL Parameter:
        id : integer (Tracker ID)

    Optional Fields (JSON):
        title
        description
        resolution_plan
        created_on
        due_date
        tracker_type (TrackerType ID)
        status (Status ID)
        severity (Severity ID)
        owner (Resource ID)

    Request Method:
        PUT
    JSON:
    {
        "title": "Updated Login Bug",
        "description": "Login issue after deployment",
        "resolution_plan": "Fix authentication middleware",
        "tracker_type": 1,
        "status": 2,
        "severity": 2,
        "owner": 1,
        "created_on": "2026-02-24",
        "due_date": "2026-02-28"
    }
    Returns:
        200 - Tracker updated successfully
              {
                  "message": "Tracker updated successfully",
                  "id": <tracker_id>,
                  "title": <tracker_title>
              }

        404 - Tracker not found
        400 - Invalid JSON or other error
        405 - Only PUT method allowed
    """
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

            return JsonResponse( encode_response({
                "message": "Tracker updated successfully",
                "id": tracker.id,
                "title": tracker.title
            }), status=200)

        except Tracker.DoesNotExist:
            return JsonResponse({"error": "Tracker not found"}, status=404)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Only PUT method allowed"}, status=405)

def tracker_list(request):
    """
    Retrieve list of all Trackers.

    This API endpoint returns all tracker records
    along with related TrackerType, Status,
    Severity, and Owner details.
    Endpoint:tracker/list/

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

        return JsonResponse( encode_response(data, safe=False))

    return JsonResponse({"error": "Only GET method allowed"}, status=405)

@csrf_exempt
def add_task(request):
    """
    Create multiple Tasks.

    This API endpoint allows bulk task creation.
    The request body must contain an array (list) of task objects.
    Endpoint:task/create/
    Request Method:
        POST

    Request Body (JSON - Array of Objects):
        [
            {
                "task_name": string (required),
                "description": string,
                "phase": integer (Phase ID),
                "milestone": integer (Milestone ID),
                "status": integer (Status ID),
                "priority": integer (Severity ID),
                "due_date": date (YYYY-MM-DD),
                "assigned_to": [integer, integer] (Resource IDs - optional)
            }
        ]
    JSON:
    [
    {
        "task_name": "Design ui dashboard",
        "description": "First task description",
        "phase": 1,
        "milestone": 2,
        "status": 1,
        "priority": 2,
        "due_date": "2026-03-10",
        "assigned_to": [1, 3]
    }]
    Notes:
        - task_name is required for each object.
        - assigned_to is a ManyToMany field.
        - Related objects are assigned if IDs exist (otherwise None).

    Returns:
        201 - Tasks created successfully
              {
                  "message": "Tasks created successfully",
                  "task_ids": [1, 2, 3]
              }

        400 - Validation error or invalid payload
        405 - Invalid method
    """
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

            return JsonResponse( encode_response({
                "message": "Tasks created successfully",
                "task_ids": created_tasks
            }), status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid method"}, status=405)

@csrf_exempt
def edit_task(request):
    """
    Update multiple Tasks.

    This API endpoint allows bulk updating of tasks.
    The request body must contain an array (list) of task objects.
    Endpoint:tasks/edit/
    Request Method:
        PUT

    Request Body (JSON - Array of Objects):
        [
            {
                "id": integer (required),
                "task_name": string (optional),
                "description": string (optional),
                "phase": integer (Phase ID - optional),
                "milestone": integer (Milestone ID - optional),
                "status": integer (Status ID - optional),
                "priority": integer (Severity ID - optional),
                "due_date": date (YYYY-MM-DD - optional),
                "assigned_to": [integer, integer] (Resource IDs - optional)
            }
        ]
    JSON:
    [
    {
        "id": 1,
        "task_name": "Implement API Endpoint34",
        "description": "Create and test the API endpoint for user authentication45.",
        "phase":1,
        "milestone": 1,
        "status": 1,
        "priority": 1,
        "due_date": "2026-02-24",
        "assigned_to": [
           1
        ],
        "created_at": "2026-02-20T06:40:22.916Z"
    }]
    Notes:
        - id is required for each task object.
        - Supports partial updates.
        - assigned_to replaces existing ManyToMany relations if provided.

    Returns:
        200 - Tasks updated successfully
              {
                  "message": "Tasks updated successfully",
                  "task_ids": [1, 2]
              }

        400 - Validation error
        404 - Task not found
        405 - Only PUT method allowed
    """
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

            return JsonResponse( encode_response({
                "message": "Tasks updated successfully",
                "task_ids": updated_tasks
            }), status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Only PUT method allowed"}, status=405)

@csrf_exempt
def last_7_days_tasks(request):
    """
    Retrieve Tasks Due in the Last 7 Days.

    This API returns tasks whose due_date falls
    within the last 7 days (including today).
    Endpoint:task/last-7-days/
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

            return JsonResponse( encode_response({
                "count": tasks.count(),
                "data": task_list
            }))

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

            return JsonResponse( encode_response(data, safe=False, status=200))

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

# Expense category create
@csrf_exempt
def create_expense_category(request):
    """
    Create a new Expense Category.

    This API endpoint creates a new expense category
    or returns an error if it already exists.
    Endpoint:expense-category/create/
    Request Method:
        POST

    Request Body (JSON):
        {
            "name": string (required)
        }

    Returns:
        200 - Category created
              {
                  "message": "Category created",
                  "id": <category_id>
              }

        400 - Category already exists or name missing
        405 - Invalid request method
    """
    if request.method == "POST":
        data = json.loads(request.body)
        name = data.get("name")

        if not name:
            return JsonResponse({"error": "Category name required"}, status=400)

        category, created = ExpenseCategory.objects.get_or_create(name=name)

        if created:
            return JsonResponse( encode_response({"message": "Category created", "id": category.id}))
        else:
            return JsonResponse({"message": "Category already exists"}, status=400)
        
def list_expense_category(request):
    categories = ExpenseCategory.objects.all().values("id", "name")
    return JsonResponse( encode_response(list(categories), safe=False))

@csrf_exempt
def create_expense(request):
    """
    Create a new Expense record.
    Endpoint:expense/create/
    Request Method:
        POST
    
    Request Body (JSON):
        {
            "item_name": string (required),
            "cost": decimal (required),
            "category": integer (ExpenseCategory ID, optional),
            "incurred_by": integer (Resource ID, optional),
            "reason": string (optional)
        }
    JSON:
    {
    "item_name": "Figma Enterprise",
    "cost": 70,
    "category": 2,
    "incurred_by": 1,
    "reason": "To pay figma bill"
    }
    Returns:
        200 - Expense created
              {
                  "message": "Expense created",
                  "id": <expense_id>
              }

        400 - Required fields missing
        405 - Invalid request method
    """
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

        return JsonResponse( encode_response({"message": "Expense created", "id": expense.id}))
    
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
def create_product(request):
    """
    Create a new Product.
    Endpoint:product/create/
    Request Method:
        POST
   
    Request Body (JSON):
        {
            "product_name": string (required),
            "quantity": integer (required),
            "status": integer (Status ID, optional),
            "category": integer (ExpenseCategory ID, optional)
        }
    JSON:
    {
        "product_name": "Dektop",
        "quantity": 15,
        "status": 1,
        "category": 2
    }
    Returns:
        200 - Product created
              {
                  "message": "Product created",
                  "id": <product_id>
              }

        400 - Required fields missing
        405 - Invalid request method
    """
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

        return JsonResponse( encode_response({"message": "Product created", "id": product.id}))
    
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
    for e in products:
        data.append({
            "id": e.id,
            "product_name": e.product_name,
            "quantity": e.quantity,
            "status": e.status.status_name if e.status else None,
            "category": e.category.name if e.category else None,
        })

    return JsonResponse( encode_response(data, safe=False))  
  

@csrf_exempt
def create_sub_section(request):
    """
    Create a new SubSection (Sub Topic).
    Endpoint:sub-section/create/
    Request Method:
        POST

    Request Body (JSON):
        {
            "subtopic_name": string (required)
        }
    JSON:{
        "subtopic_name":"Live Coding Demonstration"
    }
    Returns:
        200 - Subtopic created
              {
                  "message": "Subtopic created",
                  "id": <subsection_id>
              }

        400 - Already exists or missing name
    """
    if request.method == "POST":
        data = json.loads(request.body)
        name = data.get("subtopic_name")

        if not name:
            return JsonResponse({"error": "Sub topic name required"}, status=400)

        category, created = SubSection.objects.get_or_create(subtopic_name=name)

        if created:
            return JsonResponse( encode_response({"message": "Subtopic created", "id": category.id}))
        else:
            return JsonResponse({"message": "Subtopic already exists"}, status=400)
        
def list_sub_topic(request):
    subSectionList = SubSection.objects.all().values("id", "subtopic_name")
    return JsonResponse(encode_response(list(subSectionList), safe=False)) 

@csrf_exempt
def create_course_session(request):
    """
    Create a new Course Session.
    Endpoint:course-session/create/
    Request Method:
        POST

    Request Body (JSON):
        {
            "label": string,
            "title": string (required),
            "target_date": date (YYYY-MM-DD),
            "status": integer (Status ID),
            "description": string,
            "sub_section": integer (SubSection ID),
            "trainee_attendance": [integer] (Resource IDs - optional)
        }
    JSON:
    {
    "label": "Session-1",
    "title": "React Introduction",
    "target_date": "2026-02-25",
    "status": 1,
    "description": "Basics of React",
    "sub_section": 2,
    "trainee_attendance": [1]
    }
    Notes:
        - trainee_attendance is a ManyToMany field.

    Returns:
        200 - Session created
              {
                  "message": "Course session created",
                  "id": <session_id>
              }

        400 - Title missing
    """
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

        return JsonResponse( encode_response({"message": "Course session created", "id": session.id}))       


@csrf_exempt
def edit_course_session(request, session_id):
    """
    Update an existing Course Session.
    Endpoint:course-session/edit/<int:session_id>/
    Request Method:
        PUT

    URL Parameter:
        session_id : integer

    Supports partial updates.

    Updatable Fields:
        label
        title
        target_date
        status (Status ID)
        description
        sub_section (SubSection ID)
        trainee_attendance (list of Resource IDs)
    JSON:
    {
        "label": "Session 2",
        "title": "Advanced Django",
        "target_date": "2026-02-25",
        "status": 2,
        "description": "Updated description",
        "sub_section": 2,
        "trainee_attendance": [1]
    }
    Returns:
        200 - Session updated successfully
        404 - Session not found
        400 - Exception error
    """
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

@csrf_exempt
def category_add(request):
    """
    Create a new Category.
    Endpoint:category/add/
    Request Method:
        POST

    Request Body (JSON):
        {
            "category_name": string
        }
    JSON:
    {
    "category_name": "Positive"
    }
    Returns:
        200 - Category added successfully
              {
                  "message": "Category added successfully",
                  "id": <category_id>
              }

        400 - Exception error
        405 - Invalid request
    """
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            category = Category.objects.create(
                category_name=data.get("category_name"),
            )

            return JsonResponse( encode_response({
                "message": "Category added successfully",
                "id": category.id
            }))

        except Exception as e:
            return JsonResponse({"error": str(e)})

    return JsonResponse({"error": "Invalid request"})

@csrf_exempt
def feedback_add(request):
    """
    Create a new Client Feedback entry.

    This API endpoint accepts a POST request and creates
    a new ClientFeedback record.
    Supports both JSON (application/json) and multipart/form-data.

    Endpoint:feedback/add/

    Required Fields:
        feedback_date            : date (YYYY-MM-DD format)
        client_name              : string
        category                 : integer (Category ID)

    Optional Fields:
        short_note               : string
        applies_to_full_project  : boolean (true/false)
        milestone                : integer (Milestone ID)
        proof                    : file (only for form-data)
    json:
    {
        "feedback_date": "2026-02-24",
        "client_name": "puspita",
        "category": 1,
        "short_note": "Client appreciated the new dashboard UI.",
        "applies_to_full_project": true,
        "milestone": 1
    }
    Request Method:
        POST

    Returns:
        200 - Feedback added successfully
              {
                  "message": "Feedback added successfully",
                  "id": <feedback_id>
              }

        405 - If request method is not POST
        404 - If category or milestone ID is invalid
        Error message - If validation fails or exception occurs
    """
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

        return JsonResponse( encode_response({
            "message": "Feedback added successfully",
            "id": feedback.id
        }))

    except Exception as e:
        return JsonResponse({"error": str(e)})
    
@csrf_exempt
def feedback_list(request):
    """
    Retrieve list of all Client Feedback entries.

    This API endpoint returns all feedback records
    ordered by latest first. Related Category and Milestone
    data are fetched using select_related for optimized queries.
    
    Endpoint:feedback/list/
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

        return JsonResponse( encode_response({
            "success": True,
            "data": data
        }))

    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })
@csrf_exempt
def feedback_edit(request, id):
    """
    Update an existing Client Feedback entry.

    This API endpoint updates a feedback record by its ID.
    Supports both PUT and POST methods.
    Accepts JSON (application/json) or multipart/form-data input.
    Endpoint:feedback/edit/<int:id>/
    JSON:{
        "feedback_date": "2026-02-25",
        "client_name": "XYZ Ltd",
        "category": 1,
        "milestone": 1,
        "short_note": "Updated comment",
        "applies_to_full_project": false
        }
    URL Parameter:
        id : integer (ClientFeedback ID)

    Optional Fields:
        feedback_date            : date (YYYY-MM-DD format)
        client_name              : string
        category                 : integer (Category ID)
        milestone                : integer (Milestone ID or null)
        short_note               : string
        applies_to_full_project  : boolean (true/false)
        proof                    : file (only for form-data)

    Request Method:
        PUT or POST

    Returns:
        200 - Feedback updated successfully
              {
                  "message": "Feedback updated successfully",
                  "id": <feedback_id>
              }

        404 - If feedback, category, or milestone not found
        405 - If invalid request method
        Error message - If exception occurs
    """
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

        return JsonResponse( encode_response({
            "message": "Feedback updated successfully",
            "id": feedback.id
        }))

    except Exception as e:
        return JsonResponse({"error": str(e)})    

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

@csrf_exempt
def event_type_list(request):
    """
    Retrieve list of all Event Types.

    This API endpoint returns all EventType records
    ordered by latest first.
    Endpoint:event-type/list/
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

        return JsonResponse( encode_response({
            "success": True,
            "data": data
        }))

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
    """
    Create a new Event.

    This API endpoint accepts a POST request and creates a new event.
    It supports both JSON (application/json) and form-data requests.

    Endpoint:event/add/

    Required Fields:
        title           : string
        event_datetime  : datetime (YYYY-MM-DD HH:MM:SS format)
        event_type      : integer (EventType ID)

    {
        "title": "Team Workshop",
        "event_type": 1,
        "event_datetime": "2026-02-25T14:30:00",
        "description": "Workshop for new software features"
    }
    Optional Fields:
        description     : string

    Request Method:
        POST

    Returns:
        200 - Event added successfully
              {
                  "message": "Event added successfully",
                  "id": <event_id>
              }

        405 - If request method is not POST
        Error message - If validation fails or event_type is invalid
    """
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
    """
    Retrieve list of all Events.

    This API endpoint returns all events ordered by latest
    event_datetime first. EventType is fetched using select_related
    for optimized query performance.

    Endpoint:event/list/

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

        return JsonResponse(encode_response({
            "success": True,
            "data": data
        }))

    except Exception as e:
        return JsonResponse({"error": str(e)})

@csrf_exempt
def event_update(request, id):
    """
    Update an existing Event.

    This API endpoint updates an event by its ID.
    It supports both PUT and POST methods.
    Accepts JSON (application/json) or form-data input.
    
    Endpoint: event/update/<int:id>/
    URL Parameter:
        id : integer (Event ID)

    Optional Fields:
        title           : string
        event_datetime  : datetime (YYYY-MM-DD HH:MM:SS format)
        event_type      : integer (EventType ID)
        description     : string
    
        {
            "title": "Updated Workshop Title",
            "event_type": 1,
            "event_datetime": "2026-02-26T10:00:00",
            "description": "Updated description"
        }
    Request Method:
        PUT or POST

    Returns:
        200 - Event updated successfully
              {
                  "message": "Event updated successfully",
                  "id": <event_id>
              }

        404 - If event not found
        405 - If invalid request method
        Error message - If validation fails or event_type is invalid
    """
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
    """
    Create a new Document Category.

    This API endpoint accepts a POST request with JSON data
    and creates a new document category in the database.
    Endpoint: document-category/add/

    Expected JSON Payload:
        {
            "name": "Category Name"
        }

    Request Method:
        POST

    Returns:
        201 - Category created successfully
              {
                  "message": "Document Category created successfully",
                  "id": <category_id>,
                  "name": <category_name>
              }

        400 - Validation error / exception
        405 - Invalid request method
    """
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            name = data.get("name")

            if not name:
                return JsonResponse(
                    encode_response({"error": "Category name is required"}),
                    status=400
                )

            category = DocumentCategory.objects.create(
                name=name
            )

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

    return JsonResponse(
        encode_response({"error": "Invalid request method"}),
        status=405
    )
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
        405 - Invalid request method
    """
    if request.method == "GET":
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

    return JsonResponse({"error": "Invalid request method"}, status=405)

@csrf_exempt
def document_add(request):
    """
    Upload a new Document.

    This API endpoint accepts a POST request with multipart/form-data
    and creates a new Document record with an optional category and file upload.
    
    Endpoint:document/add/
    Expected Form-Data:
        title      : string (required)
        category   : integer (optional - DocumentCategory ID)
        file       : file (required)

    Request Method:
        POST

    Returns:
        201 - Document uploaded successfully
              {
                  "message": "Document uploaded successfully",
                  "id": <document_id>,
                  "title": <title>,
                  "category": <category_name or null>,
                  "file": <file_url>,
                  "uploaded_at": <timestamp>
              }

        400 - Validation error / exception
        404 - Category not found
        405 - Invalid request method
    """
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

            return JsonResponse(encode_response({
                "message": "Document uploaded successfully",
                "id": document.id,
                "title": document.title,
                "category": document.category.name if document.category else None,
                "file": document.file.url,
                "uploaded_at": document.uploaded_at
            }), status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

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

            return JsonResponse(encode_response({
                "message": "Document List",
                "data": data
            }), safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)


@csrf_exempt
def document_update(request, pk):
    """
    Update an existing Document.

    This API endpoint accepts a POST request with multipart/form-data
    and updates the specified document fields.
    Endpoint: document/update/<int:pk>/
    URL Parameter:
        pk : integer (Document ID)

    Expected Form-Data (all optional):
        title      : string
        category   : integer (DocumentCategory ID)
        file       : file

    Request Method:
        POST

    Returns:
        200 - Document updated successfully
              {
                  "message": "Document updated successfully",
                  "id": <document_id>,
                  "title": <title>,
                  "category": <category_name or null>,
                  "file": <file_url>,
                  "updated_at": <timestamp>
              }

        404 - Document or Category not found
        400 - Validation error / exception
        405 - Invalid request method
    """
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

            return JsonResponse(encode_response({
                "message": "Document updated successfully",
                "id": document.id,
                "title": document.title,
                "category": document.category.name if document.category else None,
                "file": document.file.url if document.file else None,
                "updated_at": document.updated_at
            }))

        except Document.DoesNotExist:
            return JsonResponse({"error": "Document not found"}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Invalid request method"}, status=405)

@csrf_exempt
def add_project(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)  # Parse JSON body
            project_name = data.get("name")

            if not project_name:
                return JsonResponse({"error": "Project name is required."}, status=400)

            # Create and save project
            project = Project.objects.create(name=project_name)
            return JsonResponse({
                "message": "Project added successfully",
                "project": {
                    "id": project.id,
                    "name": project.name
                }
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON."}, status=400)

    return JsonResponse({"error": "Only POST method allowed."}, status=405)

@csrf_exempt
def add_difficulty_status(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)  # Parse JSON
            name = data.get("name")

            if not name:
                return JsonResponse({"error": "Name field is required."}, status=400)

            # Create and save DifficultyStatus
            difficulty_status = DifficultyStatus.objects.create(name=name)

            return JsonResponse({
                "message": "DifficultyStatus added successfully",
                "difficulty_status": {
                    "id": difficulty_status.id,
                    "name": difficulty_status.name
                }
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON."}, status=400)

    return JsonResponse({"error": "Only POST method allowed."}, status=405)

#There is no update form in the UI

@csrf_exempt
def create_update(request):

    if request.method == "POST":
        try:
            data = json.loads(request.body)

            project = Project.objects.get(id=data["project_id"])
            difficulty = DifficultyStatus.objects.get(id=data["difficulty_id"])
            status_obj = status.objects.get(id=data["status_id"])

            update = DailyUpdate.objects.create(
                project=project,
                status=status_obj,
                difficultyStatus=difficulty,
                skip=data.get("skip", False),
                update_details=data["update_details"],
                hours=data["hours"]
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


@csrf_exempt  # For API testing with tools like Postman
def create_project_update(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            project_id = data.get("project_id")
            member_id = data.get("member_id")
            task_update_details = data.get("task_update_details")
            overall_summary = data.get("overall_summary", "")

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

    return JsonResponse({"status": "error", "message": "Only POST allowed"}, status=405)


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