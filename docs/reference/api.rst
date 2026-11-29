Service API
===========

Opening ``/`` redirects to ``/docs``. The first public endpoint is ``GET /health``, returning HTTP 200 and
``{"status": "ok"}``. Explore ``/docs`` and ``/openapi.json`` on the running
service. Liveness does not assert external dependency readiness.

.. automodule:: app.contracts.health
   :members:

.. automodule:: app.main
   :members: create_app


``GET /ready`` returns ``{"status": "ready"}`` for the configured core service.
It does not contact optional model providers.
