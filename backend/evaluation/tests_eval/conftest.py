import pytest


@pytest.fixture(autouse=True)
def celery_eager():
    """Run Celery tasks inside the test process (no Redis or worker needed)."""
    from config.celery import app
    old = (app.conf.task_always_eager, app.conf.task_eager_propagates)
    app.conf.task_always_eager = True
    app.conf.task_eager_propagates = False
    yield
    app.conf.task_always_eager, app.conf.task_eager_propagates = old
