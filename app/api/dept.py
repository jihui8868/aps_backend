from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_session
from app.models.dept import Dept
from app.schemas.dept import DeptCreate, DeptOut, DeptUpdate

router = APIRouter(prefix="/depts", tags=["部门管理"], dependencies=[Depends(get_current_user)])


def _build_tree(depts: list[Dept]) -> list[dict]:
    """Build tree structure from flat dept list."""
    nodes: dict[str, dict] = {}
    for d in depts:
        nodes[d.id] = DeptOut.model_validate(d, from_attributes=True).model_dump(by_alias=True)
        nodes[d.id]["children"] = []

    roots: list[dict] = []
    for d in depts:
        node = nodes[d.id]
        if d.parent_id and d.parent_id in nodes:
            nodes[d.parent_id]["children"].append(node)
        else:
            roots.append(node)
    return roots


@router.get("")
async def list_depts(
    search: str | None = None,
    status: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(Dept)
    if search:
        q = q.where(or_(Dept.code.contains(search), Dept.name.contains(search)))
    if status:
        q = q.where(Dept.status == status)
    q = q.order_by(Dept.sort)
    result = await session.execute(q)
    depts = result.scalars().all()
    return _build_tree(list(depts))


@router.post("", response_model=DeptOut)
async def create_dept(body: DeptCreate, session: AsyncSession = Depends(get_session)):
    dept = Dept(**body.model_dump())
    session.add(dept)
    await session.commit()
    await session.refresh(dept)
    return dept


@router.put("/{dept_id}", response_model=DeptOut)
async def update_dept(dept_id: str, body: DeptUpdate, session: AsyncSession = Depends(get_session)):
    dept = await session.get(Dept, dept_id)
    if not dept:
        raise HTTPException(status_code=404, detail="部门不存在")
    for k, v in body.model_dump().items():
        setattr(dept, k, v)
    await session.commit()
    await session.refresh(dept)
    return dept


@router.delete("/{dept_id}")
async def delete_dept(dept_id: str, session: AsyncSession = Depends(get_session)):
    dept = await session.get(Dept, dept_id)
    if not dept:
        raise HTTPException(status_code=404, detail="部门不存在")
    await session.delete(dept)
    await session.commit()
    return {"message": "ok"}
