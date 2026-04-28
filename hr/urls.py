from django.urls import path
from . import views

urlpatterns = [

    # Resource
    path('resources/', views.resource_list, name='resource_list'),
    path('resources/create/', views.resource_create, name='resource_create'),
    path('resources/<int:pk>/update/', views.resource_update, name='resource_update'),
    path('resources/<int:pk>/delete/', views.resource_delete, name='resource_delete'),

    # Department
    path('departments/', views.department_list, name='department_list'),
    path('departments/create/', views.department_create, name='department_create'),

    # Role
    path('roles/', views.role_list, name='role_list'),
    path('roles/create/', views.role_create, name='role_create'),

    # Designation
    path('designations/', views.designation_list, name='designation_list'),
    path('designations/create/', views.designation_create, name='designation_create'),

    #meeting room
    # path('meeting-rooms/create/', views.meeting_room_create, name='meeting_room_create'),

    #meeting create
    path('meetings/create/', views.meeting_create, name='meeting_create'),
    path('meeting/edit/<int:id>/', views.meeting_edit, name='meeting_edit'),

     #status create
    path('status/create/', views.status_create, name='status_create'),
    path('status/list/', views.status_list, name='status_list'),
    #phase create
    path('create_phases/', views.phase_create, name='phase_create'),
    path('get_phases/', views.phase_list, name='phase_list'),
    path('phases/edit/<int:id>/', views.phase_edit, name='phase_edit'),

    #milestone 
    path('milestone/create/', views.milestone_create, name='milestone_create'),
    path('milestone/list/', views.milestone_list, name='milestone_list'),
    path("milestone/edit/<int:id>/", views.milestone_edit, name="milestone_edit"),

    #tracker type
    path('tracker-type/create/', views.add_tracker_type, name='tracker_type'),

    #serverity create
    path('severity/create/', views.add_severity, name='severity'),
    path('severity/list/', views.list_severities, name='severity'),

    #tracker create
    path('tracker/create/', views.add_tracker, name='tracker'),
    path('tracker/list/', views.tracker_list, name='tracker_list'),
    path("tracker/edit/<int:id>/", views.edit_tracker, name="edit_tracker"),

    #task create 
    path('task/create/', views.add_task, name='task'), 
    path('task/list/', views.task_list, name='task_list'),
    path('tasks/edit/', views.edit_task ,name="edit task"),
    path('task/last-7-days/', views.last_7_days_tasks , name="last 7 days task"),

    #expense category create
    path('expense-category/create/', views.create_expense_category, name='create_expense_category'), 
    path('expense-category/list/', views.list_expense_category, name='list_expense_category'),

    #expense create
    path('expense/create/', views.create_expense, name='create_expense'), 
    path('expense/list/', views.list_expense, name='list_expense'),

    #product create 
    path('product/create/', views.create_product, name='create_product'), 
    path('product/list/', views.list_product, name='list_expense'),

    #sub section create
    path('sub-section/create/', views.create_sub_section, name='create_sub_section'), 
    path('sub-section/list/', views.list_sub_topic, name='list_sub_topic'),

    #coures session
    path('course-session/create/', views.create_course_session, name='create_course_session'), 
    path('course-session/list/', views.list_course_session, name='list_course_session'),
    path('course-session/edit/<int:session_id>/', views.edit_course_session, name='edit_course_session'),

    #feedback category 
    path("category/add/", views.category_add),
    path("feedback/add/", views.feedback_add),
     path('feedback/list/', views.feedback_list, name='feedback_list'),
     path("feedback/edit/<int:id>/", views.feedback_edit, name="feedback_edit"),

    #event type
    path("event-type/add/", views.event_type_add, name="event_type_add"),
    path("event-type/list/", views.event_type_list, name="event_type_list"),
    path("event-type/update/<int:id>/", views.event_type_update, name="event_type_update"), 

    #event 
    path("event/add/", views.event_add, name="event_add"),
    path("event/list/", views.event_list, name="event_list"),
    path("event/update/<int:id>/", views.event_update, name="event_update"),

    #document category
    path('document-category/add/', views.document_category_add),
    path('document-category/list/', views.document_category_list),

    #document 
    path('document/add/', views.document_add),
    path('document/list/', views.document_list),
    path('document/update/<int:pk>/', views.document_update),

    path('difficulty_status/add/', views.add_difficulty_status, name='add_difficulty_status'),
    path('projects/add/',views.add_project, name='add_project'),

    path('subordinate/project-updates/create/', views.create_project_update, name='create_project_update'),
    path('subordinate/project-updates/list', views.list_project_updates, name='list_project_updates'),

    path("updates/", views.get_updates),
    path("update/<int:id>/", views.get_update),
    path("create-update/", views.create_update),

]
