from datetime import datetime
from enum import Enum
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Float, Text, Boolean, DateTime, ForeignKey,
    UniqueConstraint, Index, CheckConstraint, Enum as SQLEnum
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
from app.core.database import Base


class UserStatus(str, Enum):
    """Enum for user status."""
    PENDENTE_VERIFICACAO = "pendente_verificacao"
    ATIVO = "ativo"
    SUSPENSO = "suspenso"


class AppointmentStatus(str, Enum):
    """Enum for appointment status."""
    AGENDADA = "agendada"
    REALIZADA = "realizada"
    CANCELADA = "cancelada"


class DoseStatus(str, Enum):
    """Enum for medication dose status."""
    TOMOU = "tomou"
    PULOU = "pulou"
    PENDENTE = "pendente"


class AlertLevel(str, Enum):
    """Enum for alert levels."""
    INFO = "info"
    ATENCAO = "atencao"
    CRITICO = "critico"


class ExamType(str, Enum):
    """Enum for exam types."""
    LABORATORIO = "laboratorio"
    IMAGEM = "imagem"
    FUNCIONAL = "funcional"


class HealthMetricType(str, Enum):
    """Enum for health metric types."""
    PRESSAO_ARTERIAL = "pressao_arterial"
    GLICEMIA = "glicemia"
    PESO = "peso"
    TEMPERATURA = "temperatura"
    FREQUENCIA_CARDIACA = "frequencia_cardiaca"


class RefStatus(str, Enum):
    """Enum for reference status of health metrics."""
    BAIXO = "baixo"
    NORMAL = "normal"
    ALTO = "alto"


class User(Base):
    """Users table."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[UserStatus] = mapped_column(
        SQLEnum(UserStatus), nullable=False, default=UserStatus.PENDENTE_VERIFICACAO
    )
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    failed_logins: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    locked_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    oauth_accounts = relationship("OAuthAccount", back_populates="user", cascade="all, delete-orphan")
    health_profile = relationship("HealthProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    doctors = relationship("Doctor", back_populates="user", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="user", cascade="all, delete-orphan")
    medications = relationship("Medication", back_populates="user", cascade="all, delete-orphan")
    health_metrics = relationship("HealthMetric", back_populates="user", cascade="all, delete-orphan")
    exams = relationship("Exam", back_populates="user", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="user", cascade="all, delete-orphan")
    user_preferences = relationship("UserPreferences", back_populates="user", uselist=False, cascade="all, delete-orphan")
    ai_reports = relationship("AIReport", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_users_email", "email"),
    )


class OAuthAccount(Base):
    """OAuth accounts linked to users."""
    __tablename__ = "oauth_accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    provider_user_id: Mapped[str] = mapped_column(String(255), nullable=False)
    access_token: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="oauth_accounts")

    __table_args__ = (
        UniqueConstraint("provider", "provider_user_id", name="uq_oauth_provider_user"),
        Index("idx_oauth_user_id", "user_id"),
    )


class HealthProfile(Base):
    """User health profiles."""
    __tablename__ = "health_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    birth_date: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)  # ISO 8601: YYYY-MM-DD
    sex: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)  # M / F / outro
    height_cm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    blood_type: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)  # A+, O-, B+, etc.
    allergies: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    chronic_conditions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    health_plan: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="health_profile")


class Doctor(Base):
    """Doctors linked to users."""
    __tablename__ = "doctors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    specialization: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    crm: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # Conselho Regional de Medicina
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(254), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)  # Soft delete
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="doctors")
    appointments = relationship("Appointment", back_populates="doctor")
    exams = relationship("Exam", back_populates="doctor")

    __table_args__ = (
        Index("idx_doctors_user_id", "user_id"),
        Index("idx_doctors_is_active", "is_active"),
    )


class Appointment(Base):
    """Medical appointments."""
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    doctor_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("doctors.id", ondelete="SET NULL"), nullable=True)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[AppointmentStatus] = mapped_column(
        SQLEnum(AppointmentStatus), nullable=False, default=AppointmentStatus.AGENDADA
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")

    __table_args__ = (
        Index("idx_appointments_user_id", "user_id"),
        Index("idx_appointments_doctor_id", "doctor_id"),
        Index("idx_appointments_scheduled_at", "scheduled_at"),
    )


class Medication(Base):
    """Medications prescribed to users."""
    __tablename__ = "medications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    dosage: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "500mg", "2 tablets"
    frequency: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "2x diariamente"
    schedule_times: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON: ["08:00", "20:00"]
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="medications")
    doses = relationship("MedicationDose", back_populates="medication", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_medications_user_id", "user_id"),
    )


class MedicationDose(Base):
    """Individual medication doses for adherence tracking."""
    __tablename__ = "medication_doses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    medication_id: Mapped[int] = mapped_column(Integer, ForeignKey("medications.id", ondelete="CASCADE"), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    taken_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[DoseStatus] = mapped_column(
        SQLEnum(DoseStatus), nullable=False, default=DoseStatus.PENDENTE
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    medication = relationship("Medication", back_populates="doses")

    __table_args__ = (
        Index("idx_medication_doses_medication_id", "medication_id"),
        Index("idx_medication_doses_scheduled_at", "scheduled_at"),
    )


class HealthMetric(Base):
    """Health metrics data (blood pressure, glucose, weight, etc.)."""
    __tablename__ = "health_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    metric_type: Mapped[HealthMetricType] = mapped_column(SQLEnum(HealthMetricType), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    value2: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # For diastolic (blood pressure)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)  # e.g., "mmHg", "mg/dL", "kg"
    ref_status: Mapped[RefStatus] = mapped_column(
        SQLEnum(RefStatus), nullable=False, default=RefStatus.NORMAL
    )
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="health_metrics")

    __table_args__ = (
        Index("idx_health_metrics_user_id", "user_id"),
        Index("idx_health_metrics_measured_at", "measured_at"),
        Index("idx_health_metrics_metric_type", "metric_type"),
    )


class Exam(Base):
    """Medical exams and test results."""
    __tablename__ = "exams"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    doctor_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("doctors.id", ondelete="SET NULL"), nullable=True)
    exam_type: Mapped[ExamType] = mapped_column(SQLEnum(ExamType), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)  # S3/MinIO URL
    exam_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="exams")
    doctor = relationship("Doctor", back_populates="exams")

    __table_args__ = (
        Index("idx_exams_user_id", "user_id"),
        Index("idx_exams_doctor_id", "doctor_id"),
        Index("idx_exams_exam_date", "exam_date"),
    )


class Alert(Base):
    """System-generated alerts."""
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    level: Mapped[AlertLevel] = mapped_column(SQLEnum(AlertLevel), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # e.g., "medication", "health_metric"
    source_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # ID of the source object
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="alerts")

    __table_args__ = (
        Index("idx_alerts_user_id", "user_id"),
        Index("idx_alerts_is_read", "is_read"),
        Index("idx_alerts_level", "level"),
    )


class UserPreferences(Base):
    """User UI and notification preferences."""
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    dashboard_layout: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON: widget configuration
    theme: Mapped[str] = mapped_column(String(20), default="light", nullable=False)  # "light" or "dark"
    notifications_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    email_notifications: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    push_notifications: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    language: Mapped[str] = mapped_column(String(10), default="pt-BR", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="user_preferences")


class AIReport(Base):
    """AI-generated health analysis reports."""
    __tablename__ = "ai_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    attention_points: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON: list of concern points
    tokens_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    model: Mapped[str] = mapped_column(String(50), default="gpt-4", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="ai_reports")

    __table_args__ = (
        Index("idx_ai_reports_user_id", "user_id"),
        Index("idx_ai_reports_created_at", "created_at"),
    )
