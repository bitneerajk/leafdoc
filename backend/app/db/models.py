from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
import enum

Base = declarative_base()


class UserRole(str, enum.Enum):
    USER  = "user"
    ADMIN = "admin"


class SeverityLevel(str, enum.Enum):
    LOW    = "Low"
    MEDIUM = "Medium"
    HIGH   = "High"


class FeedbackType(str, enum.Enum):
    CORRECT   = "Correct"
    INCORRECT = "Incorrect"
    UNSURE    = "Unsure"


class User(Base):
    __tablename__ = "users"
    id            = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username      = Column(String(50),  unique=True, nullable=False, index=True)
    email         = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name     = Column(String(100), nullable=True)
    phone         = Column(String(15),  nullable=True)
    location      = Column(String(100), nullable=True)
    role          = Column(SAEnum(UserRole), default=UserRole.USER, nullable=False)
    is_active     = Column(Boolean, default=True)
    is_verified   = Column(Boolean, default=False)
    created_at    = Column(DateTime(timezone=True), server_default=func.now())
    updated_at    = Column(DateTime(timezone=True), onupdate=func.now())
    last_login    = Column(DateTime(timezone=True), nullable=True)
    predictions   = relationship("Prediction", back_populates="user", cascade="all, delete")


class Crop(Base):
    __tablename__ = "crops"
    id              = Column(Integer, primary_key=True, autoincrement=True)
    name            = Column(String(80),  unique=True, nullable=False)
    scientific_name = Column(String(120), nullable=True)
    family          = Column(String(80),  nullable=True)
    season          = Column(String(50),  nullable=True)
    origin_region   = Column(String(80),  nullable=True)
    description     = Column(Text,        nullable=True)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    diseases        = relationship("Disease", back_populates="crop", cascade="all, delete")


class Disease(Base):
    __tablename__ = "diseases"
    id             = Column(Integer, primary_key=True, autoincrement=True)
    crop_id        = Column(Integer, ForeignKey("crops.id", ondelete="CASCADE"), nullable=False)
    name           = Column(String(150), nullable=False)
    class_label    = Column(String(100), unique=True, nullable=False, index=True)
    description    = Column(Text, nullable=True)
    cause          = Column(Text, nullable=True)
    symptoms       = Column(Text, nullable=True)
    treatment      = Column(Text, nullable=True)
    pesticide      = Column(String(200), nullable=True)
    prevention     = Column(Text, nullable=True)
    severity_level = Column(SAEnum(SeverityLevel), default=SeverityLevel.MEDIUM)
    image_sample   = Column(String(255), nullable=True)
    is_healthy     = Column(Boolean, default=False)
    created_at     = Column(DateTime(timezone=True), server_default=func.now())
    updated_at     = Column(DateTime(timezone=True), onupdate=func.now())
    crop            = relationship("Crop", back_populates="diseases", lazy="selectin")
    predictions     = relationship("Prediction", back_populates="disease")


class Prediction(Base):
    __tablename__ = "predictions"
    id               = Column(Integer, primary_key=True, autoincrement=True)
    user_id          = Column(Integer, ForeignKey("users.id",    ondelete="CASCADE"),   nullable=False)
    disease_id       = Column(Integer, ForeignKey("diseases.id", ondelete="SET NULL"),  nullable=True)
    image_path       = Column(String(255), nullable=False)
    image_filename   = Column(String(100), nullable=False)
    confidence_score = Column(Float,       nullable=False)
    top_predictions  = Column(Text,        nullable=True)
    model_version    = Column(String(20),  nullable=True)
    processing_time  = Column(Float,       nullable=True)
    feedback         = Column(SAEnum(FeedbackType), nullable=True)
    notes            = Column(Text, nullable=True)
    predicted_at     = Column(DateTime(timezone=True), server_default=func.now())
    user             = relationship("User",    back_populates="predictions")
    disease          = relationship("Disease", back_populates="predictions", lazy="selectin")
