from flask import Blueprint
from flask_restful import Api, Resource
from models.user import User as UserModel

user_bp = Blueprint("users", __name__, url_prefix="/users")
api = Api(user_bp)


class UserList(Resource):
    def get(self):
        users = [user.to_dict() for user in UserModel.query.all()]

        return users, 200


class UserByID(Resource):
    def get(self, id):
        user = UserModel.query.get(id)

        if not user:
            return {"Error !: user not found."}, 404
        return user.to_dict(), 200


api.add_resource(UserList, "/")
api.add_resource(UserByID, "<int:id>")
