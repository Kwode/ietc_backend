from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Boolean, Integer, UniqueConstraint, Enum as SQLEnum, Float, MetaData, CheckConstraint
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from uuid import uuid4
import enum
from datetime import datetime, UTC

convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

Base = declarative_base(metadata=MetaData(naming_convention=convention))


def utc_now():
    return datetime.now(UTC)


def enum_values(enum_cls):
    return [member.value for member in enum_cls]


# ==========================================
# Enums
# ==========================================

class Roles(str, enum.Enum):
    STUDENT = "student"
    ADMIN = "admin"

class EnrollmentStatus(str, enum.Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    SUSPENDED = "suspended"
    EXPIRED = "expired"


class QuestionType(str, enum.Enum):
    MULTIPLE_CHOICE = "multiple_choice"
    MULTIPLE_SELECT = "multiple_select"
    TRUE_FALSE = "true_false"
    WRITTEN_RESPONSE = "written_response"


class AttemptStatus(str, enum.Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class EvaluationMethod(str, enum.Enum):
    DETERMINISTIC = "deterministic"
    AI = "ai"
    MANUAL = "manual"


Base = declarative_base()


class Profile(Base):
    __tablename__ = "profiles"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    phone = Column(String, nullable=False)
    country = Column(String, nullable=False)
    organization = Column(String, nullable=False)
    job_title = Column(String, nullable=False)
    role = Column(
        SQLEnum(
            Roles,
            name = "profile_rolles",
            values_callable = enum_values
        ),
        default=Roles.STUDENT,
        nullable=False
    )
    created_at = Column(DateTime(timezone=True), default=utc_now)
    updated_at = Column(DateTime(timezone=True), onupdate=utc_now, default=utc_now, nullable=False)

    applications = relationship("Applications", back_populates="profile", foreign_keys="Applications.user_id")
    reviews = relationship("Applications", back_populates="reviewer", foreign_keys="Applications.reviewed_by")
    course = relationship("Courses", back_populates="profile")

class Applications(Base):
    __tablename__ = "applications"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    course_id = Column(UUID(as_uuid=True), ForeignKey("courses.id"))
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    country = Column(String, nullable=False)
    organization = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    professional_experience = Column(Text, nullable=True)
    privacy_consent = Column(Boolean, default=False, nullable=False)
    admin_notes = Column(Text, nullable=True)
    reviewed_by = Column(UUID(as_uuid=True), ForeignKey("profiles.id"), index=True, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    invited_at = Column(DateTime(timezone=True), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("profiles.id"), index=True, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), nullable=False, onupdate=utc_now, default=utc_now)
    
    profile = relationship("Profile", back_populates="applications", foreign_keys=[user_id])
    reviewer = relationship("Profile", back_populates="reviews", foreign_keys=[reviewed_by])
    course = relationship("Courses", back_populates="application")

class Courses(Base):
    __tablename__ = "courses"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    code = Column(String, nullable=False)
    slug = Column(String, nullable=True, unique=True)
    title = Column(String, nullable=True)
    description = Column(Text, nullable=False)
    instructor_id = Column(UUID(as_uuid=True), ForeignKey("instructors.id"))
    passing_score = Column(Integer, default=70)
    created_by = Column(UUID(as_uuid=True), ForeignKey("profiles.id"))
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    application = relationship("Applications", back_populates="course")
    profile = relationship("Profile", back_populates="course")
    enrollments = relationship("Enrollment", back_populates="course")
    presentations = relationship("Presentation", back_populates="course")
    instructor = relationship("Instructor", back_populates="courses")



class Enrollment(Base):
    __tablename__ = "enrollments"
    __table_args__ = (
        UniqueConstraint("student_id", "course_id", name="uq_enrollments_student_course"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    student_id = Column(
        UUID(as_uuid=True), ForeignKey("profiles.id"), index=True, nullable=False
    )
    course_id = Column(
        UUID(as_uuid=True), ForeignKey("courses.id"), index=True, nullable=False
    )
    status = Column(
        SQLEnum(
            EnrollmentStatus,
            name="enrollment_status",
            values_callable=enum_values,
        ),
        default=EnrollmentStatus.ACTIVE,
        nullable=False,
    )
    enrolled_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)

    student = relationship("Profile", back_populates="enrollments")
    course = relationship("Courses", back_populates="enrollments")
    assessment_attempts = relationship("AssessmentAttempt", back_populates="enrollment")
    presentation_progress = relationship(
        "PresentationProgress", back_populates="enrollment"
    )
    activity_progress = relationship("ActivityProgress", back_populates="enrollment")
    certificate = relationship(
        "Certificate", back_populates="enrollment", uselist=False
    )


# ==========================================
# 4.6 Presentations
# ==========================================


class Presentation(Base):
    __tablename__ = "presentations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    course_id = Column(
        UUID(as_uuid=True), ForeignKey("courses.id"), index=True, nullable=False
    )
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    storage_path = Column(Text, nullable=True)
    external_video_url = Column(Text, nullable=True)
    duration_seconds = Column(Float, nullable=False)
    position = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    course = relationship("Courses", back_populates="presentations")
    activities = relationship("Activity", back_populates="presentation")
    progress_records = relationship(
        "PresentationProgress", back_populates="presentation"
    )


# ==========================================
# 4.7 Learning Activities
# ==========================================


class Activity(Base):
    __tablename__ = "activities"
    __table_args__ = (
        CheckConstraint(
            "pause_at >= 0 AND pause_at <= resume_at",
            name="ck_activities_valid_timestamps",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    presentation_id = Column(
        UUID(as_uuid=True), ForeignKey("presentations.id"), index=True, nullable=False
    )
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    pause_at = Column(Float, nullable=False)
    resume_at = Column(Float, nullable=False)
    enabled = Column(Boolean, default=False, nullable=False)
    required = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    presentation = relationship("Presentation", back_populates="activities")
    assessment = relationship(
        "Assessment", back_populates="activity", uselist=False
    )
    progress_records = relationship("ActivityProgress", back_populates="activity")


# ==========================================
# 4.8 Assessments
# ==========================================


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    activity_id = Column(
        UUID(as_uuid=True),
        ForeignKey("activities.id"),
        unique=True,
        index=True,
        nullable=False,
    )
    title = Column(String(255), nullable=False)
    instructions = Column(Text, nullable=True)
    scenario = Column(Text, nullable=True)
    passing_score = Column(Integer, default=70, nullable=False)
    max_attempts = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    activity = relationship("Activity", back_populates="assessment")
    questions = relationship("Question", back_populates="assessment")
    attempts = relationship("AssessmentAttempt", back_populates="assessment")


# ==========================================
# 4.9 Questions & Question Options
# ==========================================


class Question(Base):
    __tablename__ = "questions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    assessment_id = Column(
        UUID(as_uuid=True), ForeignKey("assessments.id"), index=True, nullable=False
    )
    title = Column(String(255), nullable=False)
    question = Column(Text, nullable=False)
    question_type = Column(
        SQLEnum(
            QuestionType,
            name="question_type",
            values_callable=enum_values,
        ),
        nullable=False,
    )
    hint = Column(Text, nullable=True)
    points = Column(Integer, default=1, nullable=False)
    position = Column(Integer, nullable=False)
    rubric = Column(JSONB, nullable=True)
    model_answer = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    assessment = relationship("Assessment", back_populates="questions")
    options = relationship("QuestionOption", back_populates="question")
    answers = relationship("AssessmentAnswer", back_populates="question")


class QuestionOption(Base):
    __tablename__ = "question_options"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    question_id = Column(
        UUID(as_uuid=True), ForeignKey("questions.id"), index=True, nullable=False
    )
    label = Column(String(10), nullable=False)
    text = Column(Text, nullable=False)
    is_correct = Column(Boolean, default=False, nullable=False)
    feedback = Column(Text, nullable=True)
    feedback_video_path = Column(Text, nullable=True)
    position = Column(Integer, nullable=False)

    question = relationship("Question", back_populates="options")


# ==========================================
# 4.10 Assessment Attempts & Answers
# ==========================================


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    enrollment_id = Column(
        UUID(as_uuid=True), ForeignKey("enrollments.id"), index=True, nullable=False
    )
    assessment_id = Column(
        UUID(as_uuid=True), ForeignKey("assessments.id"), index=True, nullable=False
    )
    attempt_number = Column(Integer, nullable=False)
    status = Column(
        SQLEnum(
            AttemptStatus,
            name="attempt_status",
            values_callable=enum_values,
        ),
        default=AttemptStatus.IN_PROGRESS,
        nullable=False,
    )
    score = Column(Float, nullable=True)
    passed = Column(Boolean, nullable=True)
    started_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    enrollment = relationship("Enrollment", back_populates="assessment_attempts")
    assessment = relationship("Assessment", back_populates="attempts")
    answers = relationship("AssessmentAnswer", back_populates="attempt")


class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"
    __table_args__ = (
        UniqueConstraint(
            "attempt_id", "question_id", name="uq_assessment_answers_attempt_question"
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    attempt_id = Column(
        UUID(as_uuid=True),
        ForeignKey("assessment_attempts.id"),
        index=True,
        nullable=False,
    )
    question_id = Column(
        UUID(as_uuid=True), ForeignKey("questions.id"), index=True, nullable=False
    )
    selected_option_ids = Column(JSONB, nullable=True)
    written_answer = Column(Text, nullable=True)
    is_correct = Column(Boolean, nullable=True)
    points_awarded = Column(Float, nullable=True)
    feedback = Column(Text, nullable=True)
    evaluation_method = Column(
        SQLEnum(
            EvaluationMethod,
            name="evaluation_method",
            values_callable=enum_values,
        ),
        nullable=True,
    )
    answered_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    attempt = relationship("AssessmentAttempt", back_populates="answers")
    question = relationship("Question", back_populates="answers")


# ==========================================
# 4.11 Learning Progress
# ==========================================


class PresentationProgress(Base):
    __tablename__ = "presentation_progress"
    __table_args__ = (
        UniqueConstraint(
            "enrollment_id",
            "presentation_id",
            name="uq_presentation_progress_enrollment_presentation",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    enrollment_id = Column(
        UUID(as_uuid=True), ForeignKey("enrollments.id"), index=True, nullable=False
    )
    presentation_id = Column(
        UUID(as_uuid=True), ForeignKey("presentations.id"), index=True, nullable=False
    )
    last_position = Column(Float, default=0.0, nullable=False)
    furthest_position = Column(Float, default=0.0, nullable=False)
    completed = Column(Boolean, default=False, nullable=False)
    last_accessed_at = Column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    enrollment = relationship("Enrollment", back_populates="presentation_progress")
    presentation = relationship("Presentation", back_populates="progress_records")


class ActivityProgress(Base):
    __tablename__ = "activity_progress"
    __table_args__ = (
        UniqueConstraint(
            "enrollment_id",
            "activity_id",
            name="uq_activity_progress_enrollment_activity",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    enrollment_id = Column(
        UUID(as_uuid=True), ForeignKey("enrollments.id"), index=True, nullable=False
    )
    activity_id = Column(
        UUID(as_uuid=True), ForeignKey("activities.id"), index=True, nullable=False
    )
    completed = Column(Boolean, default=False, nullable=False)
    best_score = Column(Float, nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    enrollment = relationship("Enrollment", back_populates="activity_progress")
    activity = relationship("Activity", back_populates="progress_records")


# ==========================================
# 4.12 AI Instructors
# ==========================================


class Instructor(Base):
    __tablename__ = "instructors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(150), nullable=False)
    biography = Column(Text, nullable=True)
    portrait_path = Column(Text, nullable=True)
    voice_provider = Column(String(100), nullable=True)
    voice_id = Column(String(255), nullable=True)
    avatar_provider = Column(String(100), nullable=True)
    avatar_id = Column(String(255), nullable=True)
    system_prompt = Column(Text, nullable=True)
    active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    courses = relationship("Courses", back_populates="instructor")


# ==========================================
# 4.13 Certificates
# ==========================================


class Certificate(Base):
    __tablename__ = "certificates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    enrollment_id = Column(
        UUID(as_uuid=True),
        ForeignKey("enrollments.id"),
        unique=True,
        index=True,
        nullable=False,
    )
    certificate_number = Column(String(100), unique=True, nullable=False)
    verification_code = Column(UUID(as_uuid=True), unique=True, default=uuid4, nullable=False)
    final_score = Column(Float, nullable=False)
    file_path = Column(Text, nullable=True)
    issued_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)

    enrollment = relationship("Enrollment", back_populates="certificate")