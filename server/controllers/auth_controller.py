# server/controllers/auth_controller.py
from flask import Blueprint
from flask_jwt_extended import (
    create_access_token,
    get_jwt_identity,
    jwt_required,
)
from flask_restful import Api, Resource
from models.user import User as UserModel
from utils.errors import NotFound

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
api = Api(auth_bp)


class Me(Resource):
    @jwt_required()
    def get(self):
        """
        Get currently logged in user
        ---
        security:
          - Bearer: []
        responses:
          200:
            description: Current user object
          404:
            description: User not found
          401:
            description: Missing or invalid token
        """

        user_id = get_jwt_identity()  # get user id from token
        user = UserModel.query.get(user_id)

        if not user:
            raise NotFound("user not found")
        return user.to_dict(), 200


class Refresh(Resource):
    @jwt_required(refresh=True)
    def post(self):
        """
        Get a new access token using refresh token
        ---
        security:
          - Bearer: []
        responses:
          200:
            description: New access token
          401:
            description: Missing or invalid refresh token
        """

        user_id = get_jwt_identity()
        new_access_token = create_access_token(identity=user_id)

        return {"access_token": new_access_token}, 200


api.add_resource(Me, "/me")
api.add_resource(Refresh, "/refresh")
