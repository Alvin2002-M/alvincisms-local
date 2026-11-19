from .models import Student
import re


def generate_next_number(prefix):

    students = Student.objects.all()

    highest = 0
    pattern = rf"^{re.escape(prefix)}/\d/+(\d+)$"

    for student in students:
        admission_num = student.admission_num

        if not admission_num:
            continue

        match = re.match(pattern,str(admission_num))

        if match:
            number = int(match.group(1))

            if number > highest:
                highest = number

    return highest + 1

def generate_admission_numbers(year,prefix,start_number,digits,data):
    SEPARATOR = "/"

    generated_numbers = []

    for number in range(start_number,start_number+len(data)):
        generated_numbers.append(f"{year}{SEPARATOR}{prefix}{SEPARATOR}{number:0{digits}d}")

    return generated_numbers



