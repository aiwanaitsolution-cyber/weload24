from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from app.deps import DbSession
from app.models import KycDocument, KycStatus, RiderKycCase, RiderProfile, User
from app.schemas import KycDocumentComplete, KycPresignOut, KycPresignRequest, KycStatusOut, KycSubmitRequest
from app.services.storage import StorageError, create_upload_url
from app.deps import current_user

router = APIRouter(prefix="/rider/kyc", tags=["rider-kyc"])


def rider_case(db, user: User) -> RiderKycCase:
    rider = db.scalar(select(RiderProfile).where(RiderProfile.user_id == user.id))
    if not rider:
        rider = RiderProfile(user_id=user.id)
        db.add(rider)
        db.flush()
    case = db.scalar(select(RiderKycCase).where(RiderKycCase.rider_id == rider.id).order_by(RiderKycCase.created_at.desc()))
    if not case:
        case = RiderKycCase(rider_id=rider.id)
        db.add(case)
        db.flush()
    return case


@router.get("/status", response_model=KycStatusOut)
def get_status(db: DbSession, user: User = Depends(current_user)) -> KycStatusOut:
    if user.role != "rider":
        raise HTTPException(status_code=403, detail="Rider account required")
    case = rider_case(db, user)
    db.commit()
    return KycStatusOut(id=case.id, status=case.status, rejection_reason=case.rejection_reason, documents=[{"document_type": d.document_type, "status": d.status} for d in db.scalars(select(KycDocument).where(KycDocument.case_id == case.id))])


@router.post("/documents/presign", response_model=KycPresignOut)
def presign_document(payload: KycPresignRequest, db: DbSession, user: User = Depends(current_user)) -> KycPresignOut:
    if user.role != "rider":
        raise HTTPException(status_code=403, detail="Rider account required")
    case = rider_case(db, user)
    try:
        object_key, upload_url = create_upload_url(user.id, payload.document_type, payload.mime_type)
    except StorageError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    db.add(KycDocument(case_id=case.id, document_type=payload.document_type, object_key=object_key, mime_type=payload.mime_type, status="pending_upload"))
    db.commit()
    return KycPresignOut(document_type=payload.document_type, object_key=object_key, upload_url=upload_url)


@router.post("/documents/complete")
def complete_document(payload: KycDocumentComplete, db: DbSession, user: User = Depends(current_user)) -> dict[str, str]:
    if user.role != "rider":
        raise HTTPException(status_code=403, detail="Rider account required")
    case = rider_case(db, user)
    document = db.scalar(select(KycDocument).where(KycDocument.case_id == case.id, KycDocument.document_type == payload.document_type, KycDocument.object_key == payload.object_key))
    if not document:
        raise HTTPException(status_code=404, detail="Presigned document not found")
    document.status = "uploaded"
    db.commit()
    return {"status": "uploaded", "document_type": document.document_type}


@router.post("", response_model=KycStatusOut, status_code=status.HTTP_202_ACCEPTED)
def submit_kyc(payload: KycSubmitRequest, db: DbSession, user: User = Depends(current_user)) -> KycStatusOut:
    if user.role != "rider":
        raise HTTPException(status_code=403, detail="Rider account required")
    case = rider_case(db, user)
    user.name = payload.name
    user.email = payload.email
    case.aadhaar_last4 = payload.aadhaar_last4
    case.pan_masked = f"{payload.pan[:2]}******{payload.pan[-2:]}"
    case.dl_number = payload.dl_number
    case.status = KycStatus.SUBMITTED.value
    case.rejection_reason = None
    db.commit()
    return KycStatusOut(id=case.id, status=case.status)
