from typing import Optional, List, Dict, Any
from langchain.tools import tool
from datetime import datetime, date
from decimal import Decimal


@tool
def get_invoice_summary(user_id: str) -> str:
    """Get a summary of all invoices for a user."""
    from apps.invoices.models import Invoice
    invoices = Invoice.objects.filter(user_id=user_id)
    total = sum(i.total for i in invoices)
    pending = invoices.filter(status__in=["draft", "sent"]).count()
    overdue = invoices.filter(status="overdue").count()
    paid = invoices.filter(status="paid").count()
    return f"Total invoices: {invoices.count()}, Total amount: ₹{total:,.2f}, Pending: {pending}, Overdue: {overdue}, Paid: {paid}"


@tool
def get_pending_invoices(user_id: str) -> str:
    """Get all pending/overdue invoices for a user."""
    from apps.invoices.models import Invoice
    pending = Invoice.objects.filter(user_id=user_id, status__in=["sent", "overdue"])
    if not pending:
        return "No pending invoices found."
    result = []
    for inv in pending:
        result.append(f"#{inv.invoice_number} - {inv.client.name} - ₹{inv.total:,.2f} - Due: {inv.due_date} - Status: {inv.status}")
    return "\n".join(result)


@tool
def get_expense_summary(user_id: str) -> str:
    """Get expense summary and analytics for a user."""
    from apps.expenses.models import Expense
    from django.db.models import Sum
    total = Expense.objects.filter(user_id=user_id).aggregate(total=Sum("amount"))["total"] or 0
    count = Expense.objects.filter(user_id=user_id).count()
    monthly = Expense.objects.filter(
        user_id=user_id,
        expense_date__month=datetime.now().month,
        expense_date__year=datetime.now().year,
    ).aggregate(total=Sum("amount"))["total"] or 0
    return f"Total expenses: ₹{total:,.2f}, Count: {count}, This month: ₹{monthly:,.2f}"


@tool
def get_payroll_summary(user_id: str) -> str:
    """Get payroll summary for the organization."""
    from apps.payroll.models import Payroll, Employee
    total_employees = Employee.objects.count()
    current_payroll = Payroll.objects.filter(
        month=datetime.now().month,
        year=datetime.now().year,
    ).aggregate(total=__import__("django").db.models.Sum("net_pay"))["total"] or 0
    return f"Total employees: {total_employees}, Current month payroll: ₹{current_payroll:,.2f}"


@tool
def get_tax_summary(user_id: str) -> str:
    """Get tax summary and upcoming deadlines for a user."""
    from apps.tax.models import TaxRecord
    from django.db.models import Sum
    pending = TaxRecord.objects.filter(user_id=user_id, status="pending").aggregate(total=Sum("tax_amount"))["total"] or 0
    paid = TaxRecord.objects.filter(user_id=user_id, status="paid").aggregate(total=Sum("tax_amount"))["total"] or 0
    upcoming = TaxRecord.objects.filter(user_id=user_id, due_date__gte=date.today(), status="pending").count()
    return f"Pending tax: ₹{pending:,.2f}, Paid: ₹{paid:,.2f}, Upcoming deadlines: {upcoming}"


@tool
def calculate_gst(amount: float, rate: float = 18) -> str:
    """Calculate GST amount for a given amount and rate."""
    gst = amount * (rate / 100)
    total = amount + gst
    return f"Amount: ₹{amount:,.2f}, GST ({rate}%): ₹{gst:,.2f}, Total with GST: ₹{total:,.2f}"


@tool
def get_upcoming_deadlines(user_id: str) -> str:
    """Get upcoming tax and compliance deadlines."""
    from apps.tax.models import TaxRecord
    from datetime import timedelta
    upcoming = TaxRecord.objects.filter(
        user_id=user_id,
        due_date__gte=date.today(),
        due_date__lte=date.today() + timedelta(days=30),
        status="pending",
    )
    if not upcoming:
        return "No upcoming deadlines in the next 30 days."
    result = []
    for t in upcoming:
        result.append(f"{t.title} - Due: {t.due_date} - ₹{t.tax_amount:,.2f}")
    return "\n".join(result)


@tool
def search_invoices(user_id: str, query: str) -> str:
    """Search invoices by number, client name, or status."""
    from apps.invoices.models import Invoice
    from django.db.models import Q
    invoices = Invoice.objects.filter(
        Q(user_id=user_id),
        Q(invoice_number__icontains=query) |
        Q(client__name__icontains=query) |
        Q(status__icontains=query),
    )[:5]
    if not invoices:
        return "No matching invoices found."
    return "\n".join([f"#{i.invoice_number} - {i.client.name} - ₹{i.total:,.2f} - {i.status}" for i in invoices])


@tool
def calculate_payroll(basic_salary: float, hra: float = 0, da: float = 0,
                      conveyance: float = 0, medical: float = 0,
                      special: float = 0, bonus: float = 0) -> str:
    """Calculate payroll breakdown with all deductions."""
    gross = basic_salary + hra + da + conveyance + medical + special + bonus
    pf = min(basic_salary * 0.12, 1800)
    tax = 0
    if gross > 75000:
        tax = gross * 0.1
    deductions = pf + tax
    net = gross - deductions
    return (
        f"Salary Breakdown:\n"
        f"Basic: ₹{basic_salary:,.2f}\n"
        f"HRA: ₹{hra:,.2f}\n"
        f"DA: ₹{da:,.2f}\n"
        f"Conveyance: ₹{conveyance:,.2f}\n"
        f"Medical: ₹{medical:,.2f}\n"
        f"Special: ₹{special:,.2f}\n"
        f"Bonus: ₹{bonus:,.2f}\n"
        f"---\n"
        f"Gross Pay: ₹{gross:,.2f}\n"
        f"PF Deduction: ₹{pf:,.2f}\n"
        f"Tax Deduction: ₹{tax:,.2f}\n"
        f"Total Deductions: ₹{deductions:,.2f}\n"
        f"Net Pay: ₹{net:,.2f}"
    )


tools = [
    get_invoice_summary,
    get_pending_invoices,
    get_expense_summary,
    get_payroll_summary,
    get_tax_summary,
    calculate_gst,
    get_upcoming_deadlines,
    search_invoices,
    calculate_payroll,
]
