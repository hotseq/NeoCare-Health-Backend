#from fastapi.security import OAuth2PasswordBearer

# tokenUrl tiene que ser el endpoint de login
#oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Esto le dice a Swagger UI que use "password flow"
#from fastapi.openapi.models import OAuthFlows as OAuthFlowsModel, OAuthFlowPassword

#oauth2_scheme.openapi_schema = OAuthFlowsModel(
#    password=OAuthFlowPassword(tokenUrl="/auth/login")
#)