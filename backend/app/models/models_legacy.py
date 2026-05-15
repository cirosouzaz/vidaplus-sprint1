"""
VidaPlus — Modelos SQLAlchemy
Arquivo gerado para documentar a estrutura do banco de dados.
"""

from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import (
    Boolean, DateTime, Enum, Float, ForeignKey,
    Integer, String, Text, func, UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# ──────────────────────────────────────────────
# ENUMERADORES
# ──────────────────────────────────────────────

class AccountStatus(str, PyEnum):
    PENDING    = "pendente_verificacao"
    ACTIVE     = "ativo"
    SUSPENDED  = "suspenso"


class AppointmentStatus(str, PyEnum):
    SCHEDULED  = "agendada"
    COMPLETED  = "realizada"
    CANCELLED  = "cancelada"
    MISSED     = "perdida"


class DoseStatus(str, PyEnum):
    TAKEN      = "tomou"
    SKIPPED    = "pulou"
    PENDING    = "pendente"


class MetricType(str, PyEnum):
    BLOOD_PRESSURE = "pressao_arterial"
    WEIGHT         = "peso"
    GLUCOSE        = "glicemia"
    HEART_RATE     = "frequencia_cardiaca"
    OXYGEN_SAT     = "saturacao_o2"
    TEMPERATURE    = "temperatura"


class AlertLevel(str, PyEnum):
    INFO     = "info"
    ATTENTION = "atencao"
    CRITICAL = "critico"


class ExamType(str, PyEnum):
    LABORATORY = "laboratorio"
    IMAGING    = "imagem"
    FUNCTIONAL = "funcional"


# ──────────────────────────────────────────────
# TABELAS
# ──────────────────────────────────────────────

class User(Base):
    """Usuário autenticado da plataforma."""
    __tablename__ = "users"

    id:           Mapped[int]           = mapped_column(Integer, primary_key=True)
    full_name:    Mapped[str]           = mapped_column(String(150))
    email:        Mapped[str]           = mapped_column(String(254), unique=True, index=True)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255))  # None para OAuth
    status:       Mapped[AccountStatus] = mapped_column(Enum(AccountStatus), default=AccountStatus.PENDING)
    email_verified: Mapped[bool]        = mapped_column(Boolean, default=False)
    failed_logins: Mapped[int]          = mapped_column(Integer, default=0)
    locked_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at:   Mapped[datetime]      = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at:   Mapped[datetime]      = mapped_column(DateTime(timezone=True), onupdate=func.now())

    # Relacionamentos
    oauth_accounts:  Mapped[list["OAuthAccount"]]  = relationship(back_populates="user", cascade="all, delete-orphan")
    health_profile:  Mapped[Optional["HealthProfile"]] = relationship(back_populates="user", uselist=False)
    doctors:         Mapped[list["Doctor"]]         = relationship(back_populates="user")
    appointments:    Mapped[list["Appointment"]]    = relationship(back_populates="user")
    medications:     Mapped[list["Medication"]]     = relationship(back_populates="user")
    metrics:         Mapped[list["HealthMetric"]]   = relationship(back_populates="user")
    exams:           Mapped[list["Exam"]]           = relationship(back_populates="user")
    alerts:          Mapped[list["Alert"]]          = relationship(back_populates="user")
    preferences:     Mapped[Optional["UserPreferences"]] = relationship(back_populates="user", uselist=False)


class OAuthAccount(Base):
    """Conta de provedor OAuth vinculada ao usuário."""
    __tablename__ = "oauth_accounts"
    __table_args__ = (UniqueConstraint("provider", "provider_user_id"),)

    id:               Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id:          Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    provider:         Mapped[str] = mapped_column(String(50))   # "google"
    provider_user_id: Mapped[str] = mapped_column(String(255))
    access_token:     Mapped[Optional[str]] = mapped_column(Text)
    created_at:       Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped[User] = relationship(back_populates="oauth_accounts")


class HealthProfile(Base):
    """Perfil de saúde do usuário (1-para-1)."""
    __tablename__ = "health_profiles"

    id:            Mapped[int]           = mapped_column(Integer, primary_key=True)
    user_id:       Mapped[int]           = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    birth_date:    Mapped[Optional[str]] = mapped_column(String(10))   # ISO date
    sex:           Mapped[Optional[str]] = mapped_column(String(10))   # "M" | "F" | "outro"
    height_cm:     Mapped[Optional[float]] = mapped_column(Float)
    blood_type:    Mapped[Optional[str]] = mapped_column(String(5))    # "A+", "O-" etc.
    allergies:     Mapped[Optional[str]] = mapped_column(Text)
    chronic_conditions: Mapped[Optional[str]] = mapped_column(Text)
    health_plan:   Mapped[Optional[str]] = mapped_column(String(200))
    updated_at:    Mapped[datetime]      = mapped_column(DateTime(timezone=True), onupdate=func.now())

    user: Mapped[User] = relationship(back_populates="health_profile")


class Doctor(Base):
    """Médico vinculado ao usuário."""
    __tablename__ = "doctors"

    id:           Mapped[int]           = mapped_column(Integer, primary_key=True)
    user_id:      Mapped[int]           = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    full_name:    Mapped[str]           = mapped_column(String(150))
    crm:          Mapped[Optional[str]] = mapped_column(String(30))
    specialty:    Mapped[Optional[str]] = mapped_column(String(100))
    phone:        Mapped[Optional[str]] = mapped_column(String(20))
    email:        Mapped[Optional[str]] = mapped_column(String(254))
    address:      Mapped[Optional[str]] = mapped_column(Text)
    notes:        Mapped[Optional[str]] = mapped_column(Text)
    is_active:    Mapped[bool]          = mapped_column(Boolean, default=True)
    created_at:   Mapped[datetime]      = mapped_column(DateTime(timezone=True), server_default=func.now())

    user:         Mapped[User]          = relationship(back_populates="doctors")
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="doctor")


class Appointment(Base):
    """Consulta médica (passada ou futura)."""
    __tablename__ = "appointments"

    id:           Mapped[int]              = mapped_column(Integer, primary_key=True)
    user_id:      Mapped[int]              = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    doctor_id:    Mapped[Optional[int]]    = mapped_column(ForeignKey("doctors.id", ondelete="SET NULL"))
    datetime:     Mapped[datetime]         = mapped_column(DateTime(timezone=True))
    specialty:    Mapped[Optional[str]]    = mapped_column(String(100))
    location:     Mapped[Optional[str]]    = mapped_column(String(300))
    reason:       Mapped[Optional[str]]    = mapped_column(Text)
    diagnosis:    Mapped[Optional[str]]    = mapped_column(Text)
    notes:        Mapped[Optional[str]]    = mapped_column(Text)
    next_return:  Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status:       Mapped[AppointmentStatus] = mapped_column(Enum(AppointmentStatus))
    created_at:   Mapped[datetime]         = mapped_column(DateTime(timezone=True), server_default=func.now())

    user:   Mapped[User]           = relationship(back_populates="appointments")
    doctor: Mapped[Optional[Doctor]] = relationship(back_populates="appointments")


class Medication(Base):
    """Medicamento em uso pelo usuário."""
    __tablename__ = "medications"

    id:           Mapped[int]           = mapped_column(Integer, primary_key=True)
    user_id:      Mapped[int]           = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name:         Mapped[str]           = mapped_column(String(200))
    dosage:       Mapped[float]         = mapped_column(Float)
    unit:         Mapped[str]           = mapped_column(String(30))     # mg, ml, comp.
    frequency:    Mapped[str]           = mapped_column(String(50))     # 1x/dia, 2x/dia...
    schedule_times: Mapped[str]         = mapped_column(Text)           # JSON ["08:00","20:00"]
    start_date:   Mapped[str]           = mapped_column(String(10))     # ISO date
    end_date:     Mapped[Optional[str]] = mapped_column(String(10))
    prescriber:   Mapped[Optional[str]] = mapped_column(String(150))
    instructions: Mapped[Optional[str]] = mapped_column(Text)
    is_active:    Mapped[bool]          = mapped_column(Boolean, default=True)
    created_at:   Mapped[datetime]      = mapped_column(DateTime(timezone=True), server_default=func.now())

    user:  Mapped[User]       = relationship(back_populates="medications")
    doses: Mapped[list["MedicationDose"]] = relationship(back_populates="medication", cascade="all, delete-orphan")


class MedicationDose(Base):
    """Registro de dose individual de um medicamento."""
    __tablename__ = "medication_doses"

    id:            Mapped[int]        = mapped_column(Integer, primary_key=True)
    medication_id: Mapped[int]        = mapped_column(ForeignKey("medications.id", ondelete="CASCADE"))
    scheduled_at:  Mapped[datetime]   = mapped_column(DateTime(timezone=True))
    taken_at:      Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status:        Mapped[DoseStatus] = mapped_column(Enum(DoseStatus), default=DoseStatus.PENDING)
    skip_reason:   Mapped[Optional[str]] = mapped_column(String(300))

    medication: Mapped[Medication] = relationship(back_populates="doses")


class HealthMetric(Base):
    """Leitura de uma métrica de saúde."""
    __tablename__ = "health_metrics"

    id:         Mapped[int]        = mapped_column(Integer, primary_key=True)
    user_id:    Mapped[int]        = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    type:       Mapped[MetricType] = mapped_column(Enum(MetricType))
    value:      Mapped[float]      = mapped_column(Float)       # valor principal
    value2:     Mapped[Optional[float]] = mapped_column(Float)  # diastólica (pressão)
    unit:       Mapped[str]        = mapped_column(String(20))
    recorded_at: Mapped[datetime]  = mapped_column(DateTime(timezone=True))
    notes:      Mapped[Optional[str]] = mapped_column(Text)
    ref_status: Mapped[Optional[str]] = mapped_column(String(30))  # normal | atencao | critico
    created_at: Mapped[datetime]   = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped[User] = relationship(back_populates="metrics")


class Exam(Base):
    """Exame médico com arquivo opcional."""
    __tablename__ = "exams"

    id:           Mapped[int]          = mapped_column(Integer, primary_key=True)
    user_id:      Mapped[int]          = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    doctor_id:    Mapped[Optional[int]] = mapped_column(ForeignKey("doctors.id", ondelete="SET NULL"))
    type:         Mapped[ExamType]     = mapped_column(Enum(ExamType))
    name:         Mapped[str]          = mapped_column(String(200))
    performed_at: Mapped[str]          = mapped_column(String(10))   # ISO date
    lab_or_clinic: Mapped[Optional[str]] = mapped_column(String(200))
    result_text:  Mapped[Optional[str]] = mapped_column(Text)
    file_url:     Mapped[Optional[str]] = mapped_column(String(500))
    file_mime:    Mapped[Optional[str]] = mapped_column(String(100))
    notes:        Mapped[Optional[str]] = mapped_column(Text)
    return_date:  Mapped[Optional[str]] = mapped_column(String(10))
    created_at:   Mapped[datetime]     = mapped_column(DateTime(timezone=True), server_default=func.now())

    user:   Mapped[User]           = relationship(back_populates="exams")
    doctor: Mapped[Optional[Doctor]] = relationship()


class Alert(Base):
    """Alerta gerado pelo sistema para o usuário."""
    __tablename__ = "alerts"

    id:         Mapped[int]         = mapped_column(Integer, primary_key=True)
    user_id:    Mapped[int]         = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    level:      Mapped[AlertLevel]  = mapped_column(Enum(AlertLevel))
    title:      Mapped[str]         = mapped_column(String(200))
    message:    Mapped[str]         = mapped_column(Text)
    source:     Mapped[str]         = mapped_column(String(50))   # medication | metric | appointment
    source_id:  Mapped[Optional[int]] = mapped_column(Integer)
    is_read:    Mapped[bool]        = mapped_column(Boolean, default=False)
    sent_email: Mapped[bool]        = mapped_column(Boolean, default=False)
    sent_push:  Mapped[bool]        = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime]    = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped[User] = relationship(back_populates="alerts")


class UserPreferences(Base):
    """Preferências de configuração do usuário."""
    __tablename__ = "user_preferences"

    id:              Mapped[int]  = mapped_column(Integer, primary_key=True)
    user_id:         Mapped[int]  = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    theme:           Mapped[str]  = mapped_column(String(20), default="system")
    language:        Mapped[str]  = mapped_column(String(10), default="pt-BR")
    weight_unit:     Mapped[str]  = mapped_column(String(5), default="kg")
    temperature_unit: Mapped[str] = mapped_column(String(2), default="C")
    notify_email:    Mapped[bool] = mapped_column(Boolean, default=True)
    notify_push:     Mapped[bool] = mapped_column(Boolean, default=True)
    dashboard_layout: Mapped[Optional[str]] = mapped_column(Text)  # JSON de widgets
    updated_at:      Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now())

    user: Mapped[User] = relationship(back_populates="preferences")


class AIReport(Base):
    """Relatório de análise gerado pela IA."""
    __tablename__ = "ai_reports"

    id:          Mapped[int]      = mapped_column(Integer, primary_key=True)
    user_id:     Mapped[int]      = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    period_start: Mapped[str]     = mapped_column(String(10))
    period_end:   Mapped[str]     = mapped_column(String(10))
    summary:     Mapped[str]      = mapped_column(Text)
    attention_points: Mapped[Optional[str]] = mapped_column(Text)  # JSON
    suggestions: Mapped[Optional[str]]      = mapped_column(Text)  # JSON
    model_used:  Mapped[str]      = mapped_column(String(50), default="gpt-4o")
    tokens_used: Mapped[int]      = mapped_column(Integer)
    created_at:  Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
