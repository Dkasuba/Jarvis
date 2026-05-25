"""Lead and task CRUD service."""

import uuid
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, and_

from app.models.business import Lead, Task
from app.enums import LeadStage, TaskDomain, TaskPriority, TaskStatus, TaskCreatedBy
from app.schemas.business import LeadCreate, LeadUpdate, LeadRead, TaskCreate, TaskUpdate, TaskRead


class LeadService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: LeadCreate) -> LeadRead:
        lead = Lead(**data.model_dump())
        self.db.add(lead)
        self.db.commit()
        self.db.refresh(lead)
        return LeadRead.model_validate(lead)

    def list(
        self,
        owner_user_id: uuid.UUID,
        business_id: Optional[uuid.UUID] = None,
        stage: Optional[LeadStage] = None,
        include_deleted: bool = False,
    ) -> List[LeadRead]:
        q = select(Lead).where(Lead.owner_user_id == owner_user_id)
        if not include_deleted:
            q = q.where(Lead.is_deleted == False)  # noqa: E712
        if business_id:
            q = q.where(Lead.business_id == business_id)
        if stage:
            q = q.where(Lead.stage == stage)
        q = q.order_by(Lead.next_action_at.asc(), Lead.created_at.desc())
        leads = self.db.scalars(q).all()
        return [LeadRead.model_validate(l) for l in leads]

    def get(self, lead_id: uuid.UUID) -> Lead:
        lead = self.db.get(Lead, lead_id)
        if not lead or lead.is_deleted:
            raise ValueError(f"Lead {lead_id} not found")
        return lead

    def update(self, lead_id: uuid.UUID, data: LeadUpdate) -> LeadRead:
        lead = self.get(lead_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(lead, field, value)
        self.db.commit()
        self.db.refresh(lead)
        return LeadRead.model_validate(lead)

    def delete(self, lead_id: uuid.UUID) -> None:
        lead = self.get(lead_id)
        lead.is_deleted = True
        lead.deleted_at = datetime.now(timezone.utc)
        self.db.commit()

    def create_task_from_lead(
        self,
        lead_id: uuid.UUID,
        title: Optional[str],
        priority: TaskPriority,
        due_at: Optional[datetime],
        description: Optional[str],
    ) -> TaskRead:
        lead = self.get(lead_id)
        auto_title = title or f"Follow up: {lead.lead_name or 'Lead'} — {lead.product_interest or 'solar'}"
        task = Task(
            owner_user_id=lead.owner_user_id,
            business_id=lead.business_id,
            lead_id=lead_id,
            title=auto_title,
            description=description or f"Follow up with {lead.lead_name or 'lead'} regarding {lead.product_interest}.",
            task_domain=TaskDomain.business,
            priority=priority,
            due_at=due_at,
            created_by_type=TaskCreatedBy.agent,
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return TaskRead.model_validate(task)


class TaskService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: TaskCreate) -> TaskRead:
        task = Task(**data.model_dump())
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return TaskRead.model_validate(task)

    def list(
        self,
        owner_user_id: uuid.UUID,
        status: Optional[TaskStatus] = None,
        domain: Optional[TaskDomain] = None,
    ) -> List[TaskRead]:
        q = select(Task).where(
            and_(Task.owner_user_id == owner_user_id, Task.is_deleted == False)  # noqa: E712
        )
        if status:
            q = q.where(Task.status == status)
        if domain:
            q = q.where(Task.task_domain == domain)
        q = q.order_by(Task.priority.desc(), Task.due_at.asc())
        tasks = self.db.scalars(q).all()
        return [TaskRead.model_validate(t) for t in tasks]

    def get(self, task_id: uuid.UUID) -> Task:
        task = self.db.get(Task, task_id)
        if not task or task.is_deleted:
            raise ValueError(f"Task {task_id} not found")
        return task

    def update(self, task_id: uuid.UUID, data: TaskUpdate) -> TaskRead:
        task = self.get(task_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(task, field, value)
        self.db.commit()
        self.db.refresh(task)
        return TaskRead.model_validate(task)

    def delete(self, task_id: uuid.UUID) -> None:
        task = self.get(task_id)
        task.is_deleted = True
        task.deleted_at = datetime.now(timezone.utc)
        self.db.commit()
