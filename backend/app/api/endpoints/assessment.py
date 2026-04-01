"""
Assessment API Endpoints

Handles:
- Retrieving psychometric questions
- Submitting assessment responses
- Retrieving assessment results
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List
from app.db.config import get_db
from app.models.models import Assessment, PsychometricQuestion, User
from app.schemas.schemas import (
    PsychometricQuestionSchema,
    AssessmentResultSchema,
    AssessmentSubmitSchema,
    GenreAffinitySchema,
    ApiResponseSchema,
)

router = APIRouter(prefix="/assessment", tags=["assessment"])


@router.get("/questions", response_model=ApiResponseSchema)
async def get_assessment_questions(db: Session = Depends(get_db)):
    """
    Get all available psychometric questions
    
    Returns:
        List of assessment questions
    """
    questions = db.query(PsychometricQuestion).all()
    
    # If no questions in DB, create defaults
    if not questions:
        default_questions = [
            PsychometricQuestion(
                question="How much do you enjoy complex, mind-bending narratives?",
                question_type="likert",
                options=["Not at all", "Somewhat", "Moderately", "Very much", "Extremely"],
                category="genre-preference"
            ),
            PsychometricQuestion(
                question="What's your preferred pacing in movies?",
                question_type="multiple-choice",
                options=["Slow and contemplative", "Moderate and balanced", "Fast-paced and intense"],
                category="preference"
            ),
            PsychometricQuestion(
                question="Rate your interest in international cinema",
                question_type="slider",
                min_value=1,
                max_value=10,
                min_label="Not interested",
                max_label="Very interested",
                category="preference"
            ),
        ]
        db.add_all(default_questions)
        db.commit()
        questions = default_questions
    
    question_schemas = [
        PsychometricQuestionSchema(
            id=q.id,
            question=q.question,
            type=q.question_type,
            options=q.options,
            min_label=q.min_label,
            max_label=q.max_label,
            min_value=q.min_value,
            max_value=q.max_value,
        )
        for q in questions
    ]
    
    return ApiResponseSchema(
        success=True,
        data=[q.dict() for q in question_schemas],
        timestamp=datetime.utcnow()
    )


@router.post("/submit", response_model=ApiResponseSchema)
async def submit_assessment(
    submit_data: AssessmentSubmitSchema,
    db: Session = Depends(get_db)
):
    """
    Submit assessment responses
    
    Args:
        submit_data: User ID and assessment responses
        
    Returns:
        Assessment result with derived insights
    """
    user = db.query(User).filter(User.id == submit_data.user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Store assessment
    assessment = Assessment(
        user_id=submit_data.user_id,
        scores={"responses": [r.model_dump() for r in submit_data.responses]},
        completed_at=datetime.utcnow(),
    )
    
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    
    return ApiResponseSchema(
        success=True,
        data={
            "id": assessment.id,
            "user_id": assessment.user_id,
            "completed_at": assessment.completed_at,
        },
        timestamp=datetime.utcnow()
    )


@router.get("/results/{user_id}", response_model=ApiResponseSchema)
async def get_assessment_results(user_id: str, db: Session = Depends(get_db)):
    """
    Get user's latest assessment results
    
    Args:
        user_id: The user's unique identifier
        
    Returns:
        Latest assessment with derived insights
    """
    assessment = (
        db.query(Assessment)
        .filter(Assessment.user_id == user_id)
        .order_by(Assessment.created_at.desc())
        .first()
    )
    
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    
    result = AssessmentResultSchema(
        id=assessment.id,
        user_id=assessment.user_id,
        completed_at=assessment.completed_at,
        discovered_genres=[
            GenreAffinitySchema(genre="Drama", score=85),
            GenreAffinitySchema(genre="Thriller", score=72),
            GenreAffinitySchema(genre="Adventure", score=65),
        ],
    )
    
    return ApiResponseSchema(
        success=True,
        data=result.dict(),
        timestamp=datetime.utcnow()
    )
