from fastapi import APIRouter
router = APIRouter()
appointments = []

@router.get('/')
def list_appointments():
    return appointments

@router.post('/', status_code=201)
def create_appointment(item: dict):
    item['id'] = len(appointments) + 1
    appointments.append(item)
    return item
