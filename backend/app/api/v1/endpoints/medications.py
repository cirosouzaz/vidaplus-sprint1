from fastapi import APIRouter
router = APIRouter()
medications = []

@router.get('/')
def list_medications():
    return medications

@router.post('/', status_code=201)
def create_medication(item: dict):
    item['id'] = len(medications) + 1
    medications.append(item)
    return item
