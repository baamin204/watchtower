from fastapi import APIRouter
from database.selectors import get_all_programs
from .serializers import serialize_programs
from typing import List

router = APIRouter()


@router.get("/api/programs/all", tags=["Programs"])
async def all_programs():
    programs = get_all_programs()
    response = {
        program.program_name: serialize_programs(program) for program in programs
    }
    return response
