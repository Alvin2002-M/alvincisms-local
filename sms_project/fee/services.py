from .models import StudentFee




def fee_reminder(student):
    fees = StudentFee.objects.filter(student=student).select_related("fee_list")

    if not fees.exists():
        return None
    
    message = (
        "Dear parent\n"
        f"Your child {student.full_name},has the following outstanding fee balance.\n\n"
        ""
    )

    total_balance = 0

    for fee in fees:
        balance = fee.balance
        total_balance += balance

        if balance <= 0:
            return None

        message += (
            f"{fee.fee_list.category.name}: KES {balance:,.2f}\n"
            

        )
    
    if total_balance <= 0:
        return None
    message += (
        f"\nTotal fee balance is : kes{total_balance:,.2f}\n\n"
        "Kindly clear your balance at the earliest convenience\n"
        "Thank you!"


    )

    return message
