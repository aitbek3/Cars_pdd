from sqladmin import ModelView
from car_app.db.models import User


class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.username]
    name = 'User'
    name_plural = 'Users'
