from ninja_extra import NinjaExtraAPI
from ninja_jwt.controller import NinjaJWTDefaultController
from ninja_jwt.authentication import JWTAuth

from .docs_controller import DocumentController

api_v1= NinjaExtraAPI(version= '1.0.0', auth= JWTAuth())

api_v1.register_controllers(NinjaJWTDefaultController, DocumentController)