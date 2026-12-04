from fastapi.testclient import TestClient
from main import app

client = TestClient(app)



def test_root():
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert "status" in data
    assert data["status"] == "Smart Home AI Microservice en ligne"




def test_predict():
    response = client.get("/predict")

    assert response.status_code == 200

    data = response.json()

    assert "timestamp" in data
    assert "suggestions" in data
    assert "notifications_count" in data

    assert isinstance(data["suggestions"], list)
    assert isinstance(data["notifications_count"], int)



def test_predict_test():
    response = client.get(
        "/predict/test",
        params={
            "hour": 20,
            "temperature": 22,
            "is_daylight": 0,
            "is_holiday": 0,
            "is_weekend": 0,
            "day_type": "workday"
        }
    )

    assert response.status_code == 200




def test_predict_test_missing_parameters():
    response = client.get("/predict/test")

    assert response.status_code == 422




def test_metrics():
    response = client.get("/metrics")

    assert response.status_code == 200

    data = response.json()

    assert "metrics" in data
    assert "trained_at" in data
    assert "dataset_size" in data




def test_feedback_not_confirmed():
    response = client.post(
        "/feedback",
        params={
            "equipment": "Lumiere",
            "confirmed": False,
            "day_type": "workday"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ignored"




def test_feedback_confirmed():
    response = client.post(
        "/feedback",
        params={
            "equipment": "Lumiere",
            "confirmed": True,
            "day_type": "workday",
            "temperature": 22
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "status" in data
    assert "message" in data
    assert "metrics" in data




def test_feedback_batch_empty():

    payload = {
        "equipment_actions": [],
        "day_type": "workday",
        "temperature": 22,
        "is_daylight": 1
    }

    response = client.post(
        "/feedback/batch",
        json=payload
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ignored"




def test_save_missed_notification():

    payload = {
        "userId": "test-user",
        "notif": {
            "equipementId": 1,
            "equipment": "Lumiere",
            "message": "Voulez-vous allumer la lumière ?"
        }
    }

    response = client.post(
        "/notifications/missed",
        json=payload
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"




def test_get_missed_notifications():

    response = client.get(
        "/notifications/missed/test-user"
    )

    assert response.status_code == 200

    data = response.json()

    assert "missed" in data
    assert isinstance(data["missed"], list)




def test_delete_missed_notification():

    response = client.delete(
        "/notifications/missed/test-user/1"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"




def test_retrain():

    response = client.post("/retrain")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert "metrics" in data