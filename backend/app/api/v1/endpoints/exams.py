from fastapi import APIRouter
router = APIRouter()
exams = []

@router.get('/')
def list_exams():
    return exams

@router.post('/', status_code=201)
def create_exam(item: dict):
    item['id'] = len(exams) + 1
    exams.append(item)
    return item
