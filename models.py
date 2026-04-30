

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Patient:
    id: int
    name: str
    age: int
    gender: str
    phone: str
    address: str
    blood_type: str
    created_at: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d")
    )


class PatientStore:

    def __init__(self):
        self._patients: list[Patient] = []
        self._next_id: int = 1
        self._seed()

    def _seed(self):
        samples = [
            ("Ali Hussein", 35, "Male", "01001234567", "Cairo", "A+"),
            ("Fatma Ahmed", 28, "Female", "01112345678", "Alexandria", "B+"),
            ("Khaled Omar", 50, "Male", "01223456789", "Giza", "O+"),
            ("Maryam Saad", 22, "Female", "01334567890", "Mansoura", "AB-"),
            ("Youssef Kamal", 41, "Male", "01445678901", "Aswan", "A-"),
        ]
        for name, age, gender, phone, address, blood_type in samples:
            self.add(name, age, gender, phone, address, blood_type)

    # ── CRUD ──────────────────────────────────────────────────────────────

    def add(self, name, age, gender, phone, address, blood_type) -> Patient:
        p = Patient(
            self._next_id,
            name,
            int(age) if age else 0,
            gender,
            phone,
            address,
            blood_type
        )
        self._patients.append(p)
        self._next_id += 1
        return p

    def update(self, patient_id, name, age, gender, phone, address, blood_type):
        for p in self._patients:
            if p.id == patient_id:
                p.name = name
                p.age = int(age) if age else 0
                p.gender = gender
                p.phone = phone
                p.address = address
                p.blood_type = blood_type
                return True
        return False

    def delete(self, patient_id) -> bool:
        before = len(self._patients)
        self._patients = [p for p in self._patients if p.id != patient_id]
        return len(self._patients) < before

    def get_all(self) -> list[Patient]:
        return list(self._patients)

    def search(self, query: str) -> list[Patient]:
        q = query.lower()
        return [
            p for p in self._patients
            if q in p.name.lower() or q in p.phone
        ]

    def get_by_id(self, patient_id) -> Patient | None:
        return next(
            (p for p in self._patients if p.id == patient_id),
            None
        )

    # ── Statistics ────────────────────────────────────────────────────────

    def stats(self) -> dict:
        total = len(self._patients)
        male = sum(1 for p in self._patients if p.gender == "Male")
        female = sum(1 for p in self._patients if p.gender == "Female")
        avg_age = (
            sum(p.age for p in self._patients) / total
            if total else 0
        )

        blood_counts: dict[str, int] = {}
        for p in self._patients:
            blood_counts[p.blood_type] = (
                blood_counts.get(p.blood_type, 0) + 1
            )

        return {
            "total": total,
            "male": male,
            "female": female,
            "avg_age": round(avg_age, 1),
            "blood_counts": blood_counts,
        }


# ── Appointment ───────────────────────────────────────────────────────────

STATUSES = ["Scheduled", "Completed", "Cancelled"]


@dataclass
class Appointment:
    id: int
    patient_name: str
    doctor_name: str
    date: str         
    time: str          
    status: str
    notes: str = ""
    created_at: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d")
    )


class AppointmentStore:

    def __init__(self):
        self._appts: list[Appointment] = []
        self._next_id: int = 1
        self._seed()

    def _seed(self):
        samples = [
            ("Ali Hussein", "Dr. Ahmed Salem", "2025-05-10", "09:00", "Scheduled", "Routine checkup"),
            ("Fatma Ahmed", "Dr. Sara Ali", "2025-05-11", "10:30", "Completed", "Follow-up"),
            ("Khaled Omar", "Dr. Mohamed Hassan", "2025-05-12", "11:00", "Scheduled", "Knee pain"),
            ("Maryam Saad", "Dr. Nora Ibrahim", "2025-05-13", "14:00", "Cancelled", ""),
            ("Youssef Kamal", "Dr. Ahmed Salem", "2025-05-14", "09:30", "Scheduled", "Blood pressure check"),
        ]
        for patient_name, doctor_name, date, time, status, notes in samples:
            self.add(patient_name, doctor_name, date, time, status, notes)

    # ── CRUD ──────────────────────────────────────────────────────────────

    def add(self, patient_name, doctor_name, date, time, status, notes) -> Appointment:
        a = Appointment(
            self._next_id,
            patient_name,
            doctor_name,
            date,
            time,
            status,
            notes
        )
        self._appts.append(a)
        self._next_id += 1
        return a

    def update(self, appt_id, patient_name, doctor_name, date, time, status, notes) -> bool:
        for a in self._appts:
            if a.id == appt_id:
                a.patient_name = patient_name
                a.doctor_name = doctor_name
                a.date = date
                a.time = time
                a.status = status
                a.notes = notes
                return True
        return False

    def delete(self, appt_id) -> bool:
        before = len(self._appts)
        self._appts = [a for a in self._appts if a.id != appt_id]
        return len(self._appts) < before

    def get_all(self) -> list[Appointment]:
        return sorted(self._appts, key=lambda a: (a.date, a.time))

    def search(self, query: str) -> list[Appointment]:
        q = query.lower()
        return [
            a for a in self._appts
            if q in a.patient_name.lower() or q in a.doctor_name.lower()
        ]

    def get_by_id(self, appt_id) -> Appointment | None:
        return next(
            (a for a in self._appts if a.id == appt_id),
            None
        )

    def stats(self) -> dict:
        total = len(self._appts)
        scheduled = sum(1 for a in self._appts if a.status == "Scheduled")
        completed = sum(1 for a in self._appts if a.status == "Completed")
        cancelled = sum(1 for a in self._appts if a.status == "Cancelled")

        today = datetime.now().strftime("%Y-%m-%d")
        today_count = sum(1 for a in self._appts if a.date == today)

        return {
            "total": total,
            "scheduled": scheduled,
            "completed": completed,
            "cancelled": cancelled,
            "today": today_count,
        }


store = PatientStore()
appt_store = AppointmentStore()