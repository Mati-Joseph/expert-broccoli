# server/utils/validators.py
from marshmallow import Schema, ValidationError, fields, validate


class RegistrationSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=50))
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=6))


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True)


def validate_data(schema, data):
    try:
        return schema.load(data)
    except ValidationError as e:
        from utils.errors import BadRequest

        raise BadRequest(str(e.messages))
