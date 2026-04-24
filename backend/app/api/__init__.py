from flask import Blueprint

api_bp = Blueprint("api", __name__, url_prefix="/api")

from . import health  # noqa: E402, F401 — registers routes on api_bp
from . import auth  # noqa: E402, F401 — registers /auth/register and /auth/login
from . import products  # noqa: E402, F401 — registers /products and /products/<id>
from . import baskets  # noqa: E402, F401 — registers /baskets routes
from . import predictions  # noqa: E402, F401 — registers /predictions routes
from . import prices      # noqa: E402, F401 — registers /prices routes
