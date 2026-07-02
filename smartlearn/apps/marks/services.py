"""
SmartLearn Marks Upload Service
Processes Excel (.xlsx) files uploaded by lecturers.

Expected Excel format:
┌──────────────┬──────────────────┬───────┬──────────┐
│ student_id   │ student_name     │ score │ remarks  │
│ STU202400001 │ Felix Mbeki      │ 15.5  │ Good job │
│ STU202400002 │ Amina Nkolo      │ 12    │          │
└──────────────┴──────────────────┴───────┴──────────┘

- student_id column is REQUIRED and must match the database
- score must be numeric (0–20 for Cameroonian scale)
- student_name and remarks are optional
- First row is treated as header
"""
import openpyxl
from decimal import Decimal, InvalidOperation
from .models import MarkEntry, MarkUploadBatch
from apps.students.models import StudentProfile


def process_marks_excel(batch: MarkUploadBatch) -> dict:
    """
    Parse an uploaded Excel file and create/update MarkEntry records.
    Returns a summary dict with success count, error count, and error details.
    """
    batch.status = 'processing'
    batch.save(update_fields=['status'])

    errors = []
    success_count = 0
    total = 0

    try:
        wb = openpyxl.load_workbook(batch.file.path, data_only=True)
        ws = wb.active

        # Read headers from first row
        headers = []
        for cell in ws[1]:
            headers.append(str(cell.value or '').strip().lower().replace(' ', '_'))

        if 'student_id' not in headers:
            batch.status = 'failed'
            batch.errors_log = "ERROR: Column 'student_id' not found in the Excel file."
            batch.save()
            return {'success': 0, 'failed': 0, 'errors': [batch.errors_log]}

        sid_idx = headers.index('student_id')
        score_idx = headers.index('score') if 'score' in headers else None
        remarks_idx = headers.index('remarks') if 'remarks' in headers else None

        if score_idx is None:
            batch.status = 'failed'
            batch.errors_log = "ERROR: Column 'score' not found in the Excel file."
            batch.save()
            return {'success': 0, 'failed': 0, 'errors': [batch.errors_log]}

        # Process data rows (skip header row 1)
        for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if all(cell is None for cell in row):
                continue  # skip blank rows

            total += 1
            row_data = list(row)

            # Extract student ID
            student_id = str(row_data[sid_idx] or '').strip().upper()
            if not student_id:
                errors.append(f"Row {row_num}: Missing student_id — skipped.")
                continue

            # Extract score
            raw_score = row_data[score_idx]
            try:
                score = Decimal(str(raw_score)).quantize(Decimal('0.01'))
                if score < 0 or score > 20:
                    errors.append(
                        f"Row {row_num} ({student_id}): Score {score} out of range (0–20) — skipped."
                    )
                    continue
            except (InvalidOperation, TypeError, ValueError):
                errors.append(
                    f"Row {row_num} ({student_id}): Invalid score '{raw_score}' — skipped."
                )
                continue

            # Extract remarks
            remarks = ''
            if remarks_idx is not None and len(row_data) > remarks_idx:
                remarks = str(row_data[remarks_idx] or '').strip()

            # Look up student
            try:
                student = StudentProfile.objects.get(student_id=student_id)
            except StudentProfile.DoesNotExist:
                errors.append(
                    f"Row {row_num}: Student ID '{student_id}' not found in system — skipped."
                )
                continue

            # Create or update MarkEntry
            try:
                obj, created = MarkEntry.objects.update_or_create(
                    student=student,
                    course=batch.course,
                    mark_type=batch.mark_type,
                    academic_year=batch.academic_year,
                    semester=batch.semester,
                    defaults={
                        'score': score,
                        'max_score': Decimal('20.00'),
                        'remarks': remarks,
                        'entered_by': batch.uploaded_by,
                    }
                )
                success_count += 1
            except Exception as e:
                errors.append(f"Row {row_num} ({student_id}): Database error — {e}")
                continue

    except Exception as e:
        batch.status = 'failed'
        batch.errors_log = f"Fatal error reading file: {e}"
        batch.save()
        return {'success': 0, 'failed': total, 'errors': [batch.errors_log]}

    # Save batch result
    batch.status = 'completed'
    batch.records_total = total
    batch.records_success = success_count
    batch.records_failed = total - success_count
    batch.errors_log = '\n'.join(errors)
    batch.save()

    return {
        'success': success_count,
        'failed': total - success_count,
        'total': total,
        'errors': errors,
    }


def generate_marks_template(course, mark_type='ca'):
    """
    Generate a filled Excel template with enrolled students pre-listed.
    Lecturers download this, fill in scores, then upload.
    """
    from apps.courses.models import Enrollment
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    import io

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"{course.code} {mark_type.upper()} Marks"

    # Header styling
    header_fill = PatternFill(start_color='1e1b4b', end_color='1e1b4b', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=11)
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )

    # Title row
    ws.merge_cells('A1:E1')
    title_cell = ws['A1']
    title_cell.value = f"SmartLearn — {course.code}: {course.title} | {mark_type.upper()} Marks"
    title_cell.font = Font(bold=True, size=12, color='1e1b4b')
    title_cell.alignment = Alignment(horizontal='center')
    ws.row_dimensions[1].height = 25

    # Info row
    ws.merge_cells('A2:E2')
    ws['A2'].value = (
        f"Academic Year: {course.department or 'N/A'} | "
        f"Max Score: 20 | Do NOT modify column headers"
    )
    ws['A2'].font = Font(italic=True, size=9, color='6b7280')
    ws.row_dimensions[2].height = 18

    # Column headers
    headers = ['student_id', 'student_name', 'department', 'level', 'score', 'remarks']
    col_widths = [18, 28, 22, 8, 10, 30]

    for col_idx, (header, width) in enumerate(zip(headers, col_widths), start=1):
        cell = ws.cell(row=3, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = thin_border
        ws.column_dimensions[cell.column_letter].width = width

    ws.row_dimensions[3].height = 20

    # Student data rows
    enrollments = (
        Enrollment.objects.filter(course=course, is_active=True)
        .select_related('student__user')
        .order_by('student__student_id')
    )

    row_fill_even = PatternFill(start_color='f8f9ff', end_color='f8f9ff', fill_type='solid')

    for row_idx, enrollment in enumerate(enrollments, start=4):
        s = enrollment.student
        fill = row_fill_even if row_idx % 2 == 0 else None

        data = [
            s.student_id,
            s.user.get_full_name(),
            s.department or '',
            s.level or '',
            '',   # score — to be filled by lecturer
            '',   # remarks — optional
        ]

        for col_idx, value in enumerate(data, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.border = thin_border
            if fill:
                cell.fill = fill
            if col_idx == 5:  # score column
                cell.alignment = Alignment(horizontal='center')

        ws.row_dimensions[row_idx].height = 16

    # Freeze panes at row 4 (below header)
    ws.freeze_panes = 'A4'

    # Add data validation for score column (0–20)
    from openpyxl.worksheet.datavalidation import DataValidation
    dv = DataValidation(
        type='decimal',
        operator='between',
        formula1=0,
        formula2=20,
        showErrorMessage=True,
        errorTitle='Invalid Score',
        error='Score must be between 0 and 20 (Cameroonian grading scale)',
    )
    ws.add_data_validation(dv)
    if enrollments.count() > 0:
        dv.add(f"E4:E{enrollments.count() + 3}")

    # Save to BytesIO
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output
