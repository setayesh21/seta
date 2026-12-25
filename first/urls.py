from django.urls import path
# from django.contrib.auth.views import LoginView
from first import views
from first import exercise_views
from first import program_flow

app_name = 'first'

urlpatterns = [
    path('dashboard/admin/engine/', exercise_views.engine_controls, name='engine_controls'),
    path('dashboard/admin/engine/download/<str:artifact>/', exercise_views.engine_download, name='engine_download'),
    path('dashboard/admin/exercise-settings/', exercise_views.exercise_taxonomy, name='exercise_taxonomy'),
    path('dashboard/admin/exercises/', exercise_views.exercise_library, name='exercise_library'),
    path('dashboard/admin/exercises/new/', exercise_views.exercise_edit, name='exercise_create'),
    path('dashboard/admin/exercises/<int:exercise_id>/edit/', exercise_views.exercise_edit, name='exercise_edit'),
    path('dashboard/admin/exercises/<int:exercise_id>/toggle/', exercise_views.exercise_toggle, name='exercise_toggle'),
    # عمومی و احراز هویت
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/',views.login_view,name='login'),    
    path('logout/', views.logout_view, name='logout'),
    path('show-all/<str:category>/', views.show_all, name='show_all'),
    path('profile-setup/', views.profile_setup_view, name='profile_setup'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('reset-password/', views.reset_password_view, name='reset_password'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),
    path('experts/all/', views.experts_all_view, name='experts_all'),

    # داشبوردها و متخصصان
    path('dashboard/', views.athlete_dashboard_view, name='athlete_dashboard'),
    path('dashboard/programs/<int:program_id>/activate/', program_flow.activate_program, name='activate_saved_program'),
    path('programs/<int:program_id>/add/', program_flow.add_public_program, name='add_public_program'),
    path('dashboard/workout/<int:workout_log_id>/session/', program_flow.workout_session, name='workout_session'),
    path('dashboard/workout/<int:workout_log_id>/set/', program_flow.record_set_effort, name='record_set_effort'),
    path( 'dashboard/workout/<int:workout_log_id>/feedback/', views.workout_feedback_view, name='workout_feedback',),
    path('expert-dashboard/', views.expert_dashboard_view, name='expert_dashboard'),
    path( "dashboard/workout/start/", program_flow.start_workout, name="start_workout",),
    path( "dashboard/workout/<int:workout_log_id>/finish/", program_flow.finish_workout, name="finish_workout",),
    path('expert/verification/', views.expert_verification_status_view, name='expert_verification_status'),
    path('experts/', views.experts_list_view, name='experts_list'),
    path('request-coaching/<int:expert_id>/', views.request_coaching_view, name='request_coaching'),
    path('programs/', views.programs_view, name='programs'),
    path('programs/<int:program_id>/',program_flow.public_program_detail,name='public_program_detail',),
    path('experts-page/', views.experts_page_view, name='experts_page'),
    path('experts-page/<int:expert_id>/', views.expert_detail_view, name='expert_detail'),

    # ارزیابی
    path('assessment/', views.assessment_view, name='assessment'),
    path('assessment/submit/', views.submit_assessment_view, name='submit_assessment'),
    path('assessment/result/', views.assessment_result_view, name='assessment_result'),

    # مقالات
    path('articles/', views.articles_view, name='articles'),
    path('articles/detail/', views.article_detail_view, name='article_detail_general'),
    path('articles/detail/<str:article_id>/', views.article_detail_view, name='article_detail_by_id'),
    path('articles/<slug:slug>/', views.article_detail_view, name='article_detail_by_slug'),

    # ادمین
    path('dashboard/admin/', views.admin_dashboard_view, name='admin_dashboard'),
    path('dashboard/admin/expert/<int:verification_id>/approve/', views.approve_expert_view, name='approve_expert'),
    path('dashboard/admin/expert/<int:verification_id>/reject/', views.reject_expert_view, name='reject_expert'),
    path('dashboard/admin/expert-verifications/<int:verification_id>/documents/<str:document_type>/', views.admin_expert_document_view, name='admin_expert_document'),
    path('dashboard/admin/users/', views.admin_users_view, name='admin_users'),
    path('dashboard/admin/users/<int:user_id>/toggle/', views.toggle_user_active_view, name='toggle_user_active'),
    path('dashboard/admin/admins/', views.admin_management_view, name='admin_management'),
    path('dashboard/admin/admins/<int:user_id>/toggle/', views.toggle_admin_view, name='toggle_admin'),
    path('dashboard/admin/programs/', views.admin_programs_view, name='admin_programs'),
    path('dashboard/admin/programs/<int:program_id>/toggle/', views.toggle_program_active_view, name='toggle_program_active'),
    path('dashboard/admin/experts/', views.admin_experts_view, name='admin_experts'),
    path('dashboard/admin/experts/<int:expert_id>/featured/', views.toggle_expert_featured_view, name='toggle_expert_featured'),
    path('dashboard/admin/experts/<int:expert_id>/verification/', views.admin_expert_verification_view, name='admin_expert_verification'),
    path('dashboard/admin/expert-verifications/<int:verification_id>/action/', views.admin_expert_verification_action_view, name='admin_expert_verification_action'),
    path('dashboard/admin/coaching-requests/', views.admin_coaching_requests_view, name='admin_coaching_requests'),
    path('dashboard/admin/coaching-requests/<int:request_id>/action/', views.admin_coaching_request_action_view, name='admin_coaching_request_action'),

    path('customizer/', views.customizer_view, name='customizer'),
    path('customizer/settings/', views.customizer_settings_view, name='customizer_settings'),
]
