# server/controllers/user_controller.py
from flask import Blueprint, request
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required
from flask_restful import Api, Resource
from models import db
from models.user import User as UserModel
from utils.cloudinary_helper import upload_image
from utils.errors import Conflict, NotFound, Unauthorized
from utils.limiter import limiter
from utils.validators import LoginSchema, RegistrationSchema, validate_data

user_bp = Blueprint("users", __name__, url_prefix="/users")
api = Api(user_bp)
bcrypt = Bcrypt()

register_schema = RegistrationSchema()
login_schema = LoginSchema()


class UserList(Resource):
    @jwt_required()
    def get(self):
        """
        Get all users (paginated)
        ---
        security:
          - Bearer: []
        parameters:
          - name: page
            in: query
            type: integer
            default: 1
          - name: per_page
            in: query
            type: integer
            default: 10
        responses:
          200:
            description: List of users
          401:
            description: Missing or invalid token
        """

        page = request.args.get("page", 1, type=int)  # ← default page 1
        per_page = request.args.get("per_page", 10, type=int)  # ← default 10 per page

        paginated = UserModel.query.paginate(
            page=page,
            per_page=per_page,
            error_out=False,  # ← returns empty list instead of 404 on out-of-range page
        )

        # users = [user.to_dict() for user in UserModel.query.all()]
        return {
            "users": [u.to_dict() for u in paginated.items],
            "pagination": {
                "page": paginated.page,
                "per_page": paginated.per_page,
                "total": paginated.total,
                "pages": paginated.pages,
                "has_next": paginated.has_next,
                "has_prev": paginated.has_prev,
            },
        }, 200


class UserByID(Resource):
    """
    Get a single user by ID
    ---
    security:
      - Bearer: []
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: User object
      404:
        description: User not found
      401:
        description: Missing or invalid token
    """

    @jwt_required()
    def get(self, id):
        user = UserModel.query.get(id)
        if not user:
            raise NotFound("user not found")
        return user.to_dict(), 200


class Register(Resource):

    decorators = [limiter.limit("5 per minute")]

    """
        Register a new user
        ---
        consumes:
          - multipart/form-data
        parameters:
          - name: name
            in: formData
            type: string
            required: true
          - name: email
            in: formData
            type: string
            required: true
          - name: password
            in: formData
            type: string
            required: true
          - name: image
            in: formData
            type: file
            required: false
        responses:
          201:
            description: User created + tokens returned
          400:
            description: Missing or invalid fields
          409:
            description: Email already registered
        """

    def post(self):
        # validate first
        data = validate_data(
            register_schema,
            {
                "name": request.form.get("name"),
                "email": request.form.get("email"),
                "password": request.form.get("password"),
            },
        )

        file = request.files.get("image")

        if UserModel.query.filter_by(email=data["email"]).first():
            raise Conflict("email already registered")

        password_hash = bcrypt.generate_password_hash(data["password"]).decode("utf-8")

        image_url = None
        if file:
            image_url = upload_image(file)

        user = UserModel(
            name=data["name"],
            email=data["email"],
            password_hash=password_hash,
            image_url=image_url,
        )
        db.session.add(user)
        db.session.commit()

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        return {
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token,
        }, 201


class Login(Resource):
    decorators = [limiter.limit("10 per minute")]

    def post(self):
        """
        Login with email and password
        ---
        consumes:
          - multipart/form-data
        parameters:
          - name: email
            in: formData
            type: string
            required: true
          - name: password
            in: formData
            type: string
            required: true
        responses:
          200:
            description: Login successful + tokens returned
          400:
            description: Missing fields
          401:
            description: Invalid credentials
        """

        data = validate_data(
            login_schema,
            {
                "email": request.form.get("email"),
                "password": request.form.get("password"),
            },
        )

        user = UserModel.query.filter_by(email=data["email"]).first()

        if not user or not bcrypt.check_password_hash(
            user.password_hash, data["password"]
        ):
            raise Unauthorized("invalid credentials")

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        return {
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token,
        }, 200


api.add_resource(UserList, "/")
api.add_resource(UserByID, "/<int:id>")
api.add_resource(Register, "/register")
api.add_resource(Login, "/login")
