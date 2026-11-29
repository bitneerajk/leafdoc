import re
from pydantic import BaseModel, EmailStr, field_validator, model_validator, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum


class UserRoleSchema(str, Enum):
    USER  = "user"
    ADMIN = "admin"


class FeedbackSchema(str, Enum):
    CORRECT   = "Correct"
    INCORRECT = "Incorrect"
    UNSURE    = "Unsure"


class SeveritySchema(str, Enum):
    LOW    = "Low"
    MEDIUM = "Medium"
    HIGH   = "High"


class UserRegister(BaseModel):
    username:  str
    email:     EmailStr
    password:  str
    full_name: Optional[str] = None
    phone:     Optional[str] = None
    location:  Optional[str] = None

    @field_validator("username")
    @classmethod
    def username_valid(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 3 or len(v) > 50:
            raise ValueError("Username must be 3–50 characters")
        if not re.fullmatch(r"[A-Za-z0-9_.\-]+", v):
            raise ValueError("Username may contain only letters, digits, '_', '.' and '-'")
        return v.lower()

    @field_validator("full_name", "phone", "location")
    @classmethod
    def no_markup(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and re.search(r"[<>]", v):
            raise ValueError("Characters '<' and '>' are not allowed")
        return v

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserLogin(BaseModel):
    """Login with either the username (user ID) or the e-mail address.

    New clients send ``identifier``; ``email`` is still accepted so that older
    clients keep working.
    """
    identifier: Optional[str] = None
    email:      Optional[str] = None
    password:   str

    @model_validator(mode="after")
    def need_identifier(self) -> "UserLogin":
        value = (self.identifier or self.email or "").strip()
        if not value:
            raise ValueError("Enter your username or e-mail address")
        self.identifier = value
        return self


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:         int
    username:   str
    email:      str
    full_name:  Optional[str]
    phone:      Optional[str]
    location:   Optional[str]
    role:       str
    is_active:  bool
    created_at: Optional[datetime]


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone:     Optional[str] = None
    location:  Optional[str] = None


class PasswordChange(BaseModel):
    current_password: str
    new_password:     str

    @field_validator("new_password")
    @classmethod
    def pw_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class TokenResponse(BaseModel):
    access_token:  str
    refresh_token: str
    token_type:    str = "bearer"
    user:          UserResponse


class TopPrediction(BaseModel):
    class_label: str
    confidence:  float


class DiseaseInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:             int
    name:           str
    class_label:    str
    crop_name:      Optional[str]
    description:    Optional[str]
    cause:          Optional[str]
    symptoms:       Optional[str]
    treatment:      Optional[str]
    pesticide:      Optional[str]
    prevention:     Optional[str]
    severity_level: Optional[str]
    is_healthy:     bool


class PredictionResponse(BaseModel):
    id:               int
    class_label:      str
    crop:             str
    disease:          str
    is_healthy:       bool
    confidence:       float
    above_threshold:  bool
    top_predictions:  List[TopPrediction]
    processing_time:  float
    disease_info:     Optional[DiseaseInfo] = None
    image_url:        Optional[str] = None
    predicted_at:     Optional[datetime] = None


class PredictionFeedback(BaseModel):
    feedback: FeedbackSchema
    notes:    Optional[str] = None


class PredictionHistory(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:           int
    class_label:  Optional[str]
    confidence:   float
    feedback:     Optional[str]
    image_url:    Optional[str]
    predicted_at: datetime


class DiseaseCreate(BaseModel):
    crop_id:        int
    name:           str
    class_label:    str
    description:    Optional[str] = None
    cause:          Optional[str] = None
    symptoms:       Optional[str] = None
    treatment:      Optional[str] = None
    pesticide:      Optional[str] = None
    prevention:     Optional[str] = None
    severity_level: SeveritySchema = SeveritySchema.MEDIUM
    is_healthy:     bool = False


class CropResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:              int
    name:            str
    scientific_name: Optional[str]
    family:          Optional[str]
    season:          Optional[str]


class CropCreate(BaseModel):
    name:            str
    scientific_name: Optional[str] = None
    family:          Optional[str] = None
    season:          Optional[str] = None
    origin_region:   Optional[str] = None
    description:     Optional[str] = None


class MessageResponse(BaseModel):
    message: str
    success: bool = True
