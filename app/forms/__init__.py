from .auth_forms import LoginForm, RegisterForm, ForgotPasswordForm, ResetPasswordForm, ChangePasswordForm
from .organization_forms import OrganizationForm
from .user_forms import UserCreateForm, UserEditForm
from .lead_forms import LeadForm
from .customer_forms import CustomerForm
from .deal_forms import DealForm
from .task_forms import TaskForm
from .note_forms import NoteForm

__all__ = [
    "LoginForm", "RegisterForm", "ForgotPasswordForm", "ResetPasswordForm", "ChangePasswordForm",
    "OrganizationForm", "UserCreateForm", "UserEditForm",
    "LeadForm", "CustomerForm", "DealForm", "TaskForm", "NoteForm",
]
