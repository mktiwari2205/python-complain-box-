from collections import Counter, defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class Room:
    def __init__(self, room_no: str, block: str, capacity: int):
        self.room_no = room_no
        self.block = block
        self.capacity = capacity
        self.occupants: List[str] = []

    @property
    def is_available(self) -> bool:
        return len(self.occupants) < self.capacity

    def add_occupant(self, student_id: str) -> bool:
        if not self.is_available or student_id in self.occupants:
            return False
        self.occupants.append(student_id)
        return True

    def remove_occupant(self, student_id: str) -> bool:
        if student_id in self.occupants:
            self.occupants.remove(student_id)
            return True
        return False

    def __repr__(self) -> str:
        return f"Room({self.block}-{self.room_no}, {len(self.occupants)}/{self.capacity} occupants)"


class Student:
    def __init__(self, student_id: str, name: str):
        self.student_id = student_id
        self.name = name
        self.room: Optional[Room] = None

    def __repr__(self) -> str:
        loc = f"{self.room.block}-{self.room.room_no}" if self.room else "Unassigned"
        return f"Student({self.student_id}, {self.name}, Room: {loc})"


class Complaint:
    VALID_TRANSITIONS = {
        "Open": ["In-progress"],
        "In-progress": ["Resolved"],
        "Resolved": [],
    }
    PRIORITY_WEIGHTS = {"High": 1, "Medium": 2, "Low": 3}

    def __init__(
        self,
        complaint_id: str,
        student: Student,
        complaint_type: str,
        description: str,
        priority: str = "Medium",
        created_at: Optional[datetime] = None,
    ):
        if priority not in self.PRIORITY_WEIGHTS:
            raise ValueError(f"Priority must be one of {list(self.PRIORITY_WEIGHTS)}")

        self.complaint_id = complaint_id
        self.student = student
        self.block = student.room.block if student.room else "Unassigned"
        self.complaint_type = complaint_type
        self.description = description
        self.priority = priority
        self.status = "Open"
        self.created_at = created_at or datetime.now()
        self.resolved_at: Optional[datetime] = None

    def advance_status(self, new_status: str, timestamp: Optional[datetime] = None) -> None:
        if new_status not in self.VALID_TRANSITIONS[self.status]:
            raise ValueError(
                f"Invalid transition: cannot move from '{self.status}' to '{new_status}'."
            )
        self.status = new_status
        if new_status == "Resolved":
            self.resolved_at = timestamp or datetime.now()

    @property
    def resolution_hours(self) -> Optional[float]:
        if self.resolved_at is None:
            return None
        return round((self.resolved_at - self.created_at).total_seconds() / 3600, 2)

    def __repr__(self) -> str:
        return (
            f"[{self.complaint_id}] Priority: {self.priority} | Status: {self.status} | "
            f"Type: {self.complaint_type} | Block: {self.block} | Desc: {self.description}"
        )


class HostelTracker:
    def __init__(self):
        self.rooms: Dict[str, Room] = {}
        self.students: Dict[str, Student] = {}
        self.complaints: List[Complaint] = []

    def add_room(self, room_no: str, block: str, capacity: int) -> Room:
        room = Room(room_no, block, capacity)
        self.rooms[room_no] = room
        return room

    def register_student(self, student_id: str, name: str) -> Student:
        student = Student(student_id, name)
        self.students[student_id] = student
        return student

    def allocate_room(self, student_id: str, room_no: str) -> bool:
        student = self.students.get(student_id)
        room = self.rooms.get(room_no)
        if not student or not room or student.room is not None:
            return False
        if room.add_occupant(student_id):
            student.room = room
            return True
        return False

    def log_complaint(
        self,
        complaint_id: str,
        student_id: str,
        complaint_type: str,
        description: str,
        priority: str = "Medium",
    ) -> Complaint:
        student = self.students.get(student_id)
        if not student:
            raise KeyError(f"Student ID '{student_id}' not found.")
        complaint = Complaint(complaint_id, student, complaint_type, description, priority)
        self.complaints.append(complaint)
        return complaint

    def get_prioritized_queue(self, include_resolved: bool = False) -> List[Complaint]:
        pool = (
            self.complaints
            if include_resolved
            else [c for c in self.complaints if c.status != "Resolved"]
        )
        return sorted(
            pool,
            key=lambda c: (Complaint.PRIORITY_WEIGHTS[c.priority], c.created_at),
        )

    def analytics_report(self) -> Dict[str, object]:
        by_type = dict(Counter(c.complaint_type for c in self.complaints))

        by_block: Dict[str, int] = defaultdict(int)
        for c in self.complaints:
            by_block[c.block] += 1

        resolved_times = [
            c.resolution_hours for c in self.complaints if c.resolution_hours is not None
        ]
        avg_resolution_hrs = (
            round(sum(resolved_times) / len(resolved_times), 2)
            if resolved_times
            else 0.0
        )

        return {
            "complaint_types": by_type,
            "average_resolution_hours": avg_resolution_hrs,
            "complaints_by_block": dict(by_block),
        }


def seed_sample_data(tracker: HostelTracker):
    """Preloads initial demo rooms, students, allocations, and tickets."""
    tracker.add_room("101", "Block A", 2)
    tracker.add_room("204", "Block B", 1)

    tracker.register_student("S01", "Aarav Sharma")
    tracker.register_student("S02", "Meera Nair")
    tracker.register_student("S03", "Rohan Verma")

    tracker.allocate_room("S01", "101")
    tracker.allocate_room("S02", "101")
    tracker.allocate_room("S03", "204")

    tracker.log_complaint("C1", "S01", "Wi-Fi", "Router intermittent disconnects", "Low")
    tracker.log_complaint("C2", "S03", "Electrical", "Sparking switchboard", "High")
    tracker.log_complaint("C3", "S02", "Plumbing", "Leaking faucet", "Medium")


def main_cli():
    tracker = HostelTracker()
    seed_sample_data(tracker)

    while True:
        print("\n" + "=" * 45)
        print("      HOSTEL WARDEN MANAGEMENT PORTAL")
        print("=" * 45)
        print("1. Add Room")
        print("2. Register Student")
        print("3. Allocate Room to Student")
        print("4. Log Complaint")
        print("5. View Prioritized Complaint Queue")
        print("6. Update Complaint Status")
        print("7. View Analytics Report")
        print("8. List All Rooms & Students")
        print("9. Exit")
        
        choice = input("\nSelect an option (1-9): ").strip()

        if choice == "1":
            room_no = input("Enter Room Number: ").strip()
            block = input("Enter Block Name: ").strip()
            try:
                capacity = int(input("Enter Room Capacity: ").strip())
                tracker.add_room(room_no, block, capacity)
                print(f"-> Success: Room {block}-{room_no} created successfully.")
            except ValueError:
                print("-> Error: Capacity must be a valid integer.")

        elif choice == "2":
            student_id = input("Enter Student ID: ").strip()
            name = input("Enter Student Name: ").strip()
            if student_id in tracker.students:
                print("-> Error: Student ID already exists.")
            else:
                tracker.register_student(student_id, name)
                print(f"-> Success: Student {name} registered.")

        elif choice == "3":
            student_id = input("Enter Student ID: ").strip()
            room_no = input("Enter Room Number: ").strip()
            success = tracker.allocate_room(student_id, room_no)
            if success:
                print(f"-> Success: Student {student_id} assigned to Room {room_no}.")
            else:
                print("-> Error: Allocation failed. Check IDs, capacity, or if already housed.")

        elif choice == "4":
            cid = input("Enter Complaint ID (e.g., C104): ").strip()
            sid = input("Enter Student ID: ").strip()
            ctype = input("Enter Type (e.g., Plumbing, Electrical, Wi-Fi): ").strip()
            desc = input("Enter Description: ").strip()
            priority = input("Enter Priority [High / Medium / Low] (default Medium): ").strip() or "Medium"
            try:
                tracker.log_complaint(cid, sid, ctype, desc, priority)
                print(f"-> Success: Complaint {cid} logged.")
            except Exception as e:
                print(f"-> Error: {e}")

        elif choice == "5":
            queue = tracker.get_prioritized_queue(include_resolved=False)
            print("\n--- Active Prioritized Complaints ---")
            if not queue:
                print("No pending complaints.")
            for c in queue:
                print(c)

        elif choice == "6":
            cid = input("Enter Complaint ID to update: ").strip()
            target_complaint = next((c for c in tracker.complaints if c.complaint_id == cid), None)
            if not target_complaint:
                print("-> Error: Complaint ID not found.")
                continue
            
            print(f"Current Status: {target_complaint.status} | Allowed Next: {Complaint.VALID_TRANSITIONS[target_complaint.status]}")
            new_status = input("Enter new status target: ").strip()
            try:
                target_complaint.advance_status(new_status)
                print(f"-> Success: Complaint {cid} updated to '{new_status}'.")
            except Exception as e:
                print(f"-> Error: {e}")

        elif choice == "7":
            report = tracker.analytics_report()
            print("\n--- Hostel Analytics Report ---")
            print(f"• Complaints by Type: {report['complaint_types']}")
            print(f"• Average Resolution Time: {report['average_resolution_hours']} hours")
            print(f"• Complaints by Block: {report['complaints_by_block']}")

        elif choice == "8":
            print("\n--- Rooms Overview ---")
            for rno, room in tracker.rooms.items():
                print(room)
            print("\n--- Students Overview ---")
            for sid, student in tracker.students.items():
                print(student)

        elif choice == "9":
            print("Exiting warden portal. Have a great day!")
            break
        else:
            print("-> Invalid choice. Please enter a number between 1 and 9.")


if __name__ == "__main__":
    main_cli()