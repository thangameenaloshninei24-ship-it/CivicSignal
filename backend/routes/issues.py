from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Literal

from database.db import get_connection


class IssueCreate(BaseModel):
    title: str
    category: str
    location: str
    description: str


router = APIRouter(
    prefix="/issues",
    tags=["Issues"]
)

class IssueStatusUpdate(BaseModel):
    status: Literal[
        "Reported",
        "Acknowledged",
        "In Progress",
        "Resolved"
    ]

@router.post("/")
def create_issue(issue: IssueCreate):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO issues (title, category, location, description)
            VALUES (?, ?, ?, ?)
            """,
            (
                issue.title,
                issue.category,
                issue.location,
                issue.description
            )
        )

        connection.commit()

        return {
            "message": "Issue submitted successfully!",
            "issue_id": cursor.lastrowid
        }

    finally:
        connection.close()

@router.get("/")
def get_issues():
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM issues
            ORDER BY created_at DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()

@router.patch("/{issue_id}/status")
def update_issue_status(
    issue_id: int,
    update: IssueStatusUpdate
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE issues
            SET status = ?
            WHERE id = ?
            """,
            (update.status, issue_id)
        )

        connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Issue not found"
            )

        return {
            "message": "Issue status updated successfully!",
            "issue_id": issue_id,
            "new_status": update.status
        }

    finally:
        connection.close()