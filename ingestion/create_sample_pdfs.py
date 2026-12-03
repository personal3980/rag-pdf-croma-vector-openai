"""Generate two fictional, text-based company handbooks. No API key needed."""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

from backend.config import PDF_DIR

HANDBOOKS = {
    "employee_handbook.pdf": ("Employee Handbook", [
        ("Time off and working arrangements", [
            ("Scope and policy ownership", "These fictional policies apply to full-time employees of Acme Digital Private Limited in India. They are demonstration data for a RAG chatbot, not legal guidance or actual employment terms. Version 1.0, effective 1 January 2026. HR owns these policies. For questions, contact hr@acme.example. Contractors and interns follow their signed agreements; their leave and benefits are not specified here."),
            ("Annual leave", "Confirmed full-time employees receive 18 working days of paid annual leave per calendar year, accrued at 1.5 days per completed month. Joiners receive prorated leave. Request leave through the HR portal at least 7 calendar days in advance; the reporting manager approves based on team coverage. Up to 5 unused days carry forward and must be used by 31 March of the next year. Other unused days lapse. Annual leave cannot be encashed during employment."),
            ("Sick and casual leave", "Employees receive 10 paid sick days and 6 paid casual days each calendar year. Notify the reporting manager before the workday begins when possible. Sick leave exceeding 2 consecutive working days requires a medical certificate. Casual leave needs manager approval at least 1 working day in advance, except emergencies. Sick and casual leave do not carry forward."),
            ("Holidays and parental leave", "The company publishes 10 paid public holidays in the HR portal each January. Employees may take 2 additional floating holidays with manager approval. Eligible employees who give birth receive 26 weeks of paid parental leave under this demo policy; other new parents receive 10 working days within 6 months of birth or adoption. Contact HR at least 30 calendar days before planned parental leave. Individual eligibility is confirmed by HR."),
            ("Working hours and remote work", "The normal schedule is Monday to Friday, 9:30 AM to 6:30 PM India time, including a 1-hour meal break. Hybrid employees attend the office 3 days per week, agreed with their manager. Temporary remote work requires prior manager approval. Overtime requires written approval in advance; this handbook does not specify overtime rates."),
        ]),
        ("Conduct, security and support", [
            ("Code of conduct", "Treat colleagues, customers and vendors respectfully. Harassment, discrimination, bullying, threats and retaliation are prohibited. Do not work while impaired. Report concerns to hr@acme.example or ethics@acme.example. HR acknowledges reports within 2 working days and investigates confidentially on a need-to-know basis. Good-faith reporting must not affect performance ratings or employment opportunities."),
            ("Conflicts of interest and gifts", "Disclose outside employment, personal financial interests in vendors and close personal relationships affecting reporting decisions to HR. Obtain written approval before outside paid work. Gifts above INR 2,000 must be declared and declined unless Compliance approves them in writing. Cash gifts and bribes are prohibited at any value."),
            ("Information security and confidentiality", "Use company-approved devices, multifactor authentication and a password manager. Never share credentials or send company data to personal email. Store confidential information only in approved systems. Do not upload employee or customer data to unapproved AI tools. Report suspected data loss or phishing to security@acme.example immediately, preferably within 1 hour of discovery. Confidentiality continues after employment ends."),
            ("Equipment and acceptable use", "The company provides one laptop and required licensed software. Employees must protect equipment and report damage promptly to IT. Installing unapproved software, sharing licenses and using company resources for illegal activities are prohibited. Return all equipment during offboarding. IT support is available at it@acme.example on working days from 9 AM to 6 PM India time."),
            ("Grievances and learning", "Employees may raise workplace grievances with HR or request an independent reviewer if their manager is involved. HR provides a status update within 7 working days. Each confirmed employee may request up to INR 20,000 per financial year for job-related training, subject to manager approval before purchase. Submit receipts within 30 calendar days. Unused learning budget does not carry forward."),
        ]),
    ]),
    "compensation_benefits_and_exit.pdf": ("Compensation, Benefits and Exit", [
        ("Compensation and benefits", [
            ("Scope", "Acme Digital Private Limited - fictional demonstration policy. Version 1.0, effective 1 January 2026. Applies to full-time employees in India. Amounts are in Indian rupees (INR). This handbook contains policy ranges, not employee salary records or personal medical information. HR confirms individual entitlements."),
            ("Pay grades", "Annual fixed gross salary bands: G1 Associate: INR 400,000 to 700,000; G2 Engineer or Specialist: INR 700,001 to 1,200,000; G3 Senior Engineer or Senior Specialist: INR 1,200,001 to 2,000,000; G4 Lead or Manager: INR 2,000,001 to 3,200,000; G5 Director: INR 3,200,001 to 5,000,000. These bands exclude variable bonus and employer-paid insurance. Grade placement depends on role scope and approved offers. An employee's exact salary is not published in these PDFs."),
            ("Payroll and performance review", "Salary is paid on the last working day of each month into the registered bank account. Submit bank-detail changes to payroll@acme.example by the 15th of the month. Payslips are available in the HR portal. Annual performance reviews occur in April. Salary increases are discretionary and depend on performance, budget and role scope; no minimum increase or bonus is guaranteed."),
            ("Health insurance facility", "Company-paid group health insurance provides INR 500,000 family-floater coverage per policy year for the employee, spouse and up to 2 dependent children under age 25. Coverage begins on the employee's joining date. Parents are not included in this base plan; employees may request a separately priced voluntary parent plan from HR. Register dependents within 30 calendar days of joining or a qualifying family change."),
            ("Claims and wellness", "For planned hospitalization, request cashless preauthorization through the insurer helpdesk at least 48 hours before admission. For emergencies, notify the insurer within 24 hours when possible. Submit reimbursement documents within 30 calendar days after discharge. Network hospitals, exclusions, waiting periods and claim approval follow the insurer's current policy booklet, which is not included here. A wellness allowance reimburses up to INR 10,000 per financial year for approved fitness or preventive-health expenses with receipts."),
            ("Travel and expenses", "Business travel requires manager approval before booking. Domestic hotel reimbursement is capped at INR 4,000 per night and meals at INR 1,000 per day, supported by receipts. Submit claims within 15 calendar days after travel. Personal travel, alcohol and unapproved upgrades are not reimbursed."),
        ]),
        ("Notice, termination and offboarding", [
            ("Probation", "New full-time employees serve 6 months of probation. HR confirms completion in writing after manager review. An extension of up to 3 months requires written notice and documented objectives. During probation, either party gives 15 calendar days of notice for ordinary separation, subject to the signed contract and applicable requirements."),
            ("Resignation and notice period", "After confirmation, employees in grades G1 to G3 must give 30 calendar days of written resignation notice. Employees in grades G4 and G5 must give 60 calendar days. Submit the resignation to the reporting manager and HR by email. The notice begins on the date HR receives it. Early release or salary in lieu of unserved notice requires written HR approval; buyout is not automatic. Leave during notice requires both manager and HR approval."),
            ("Termination policy", "Performance concerns normally begin with documented feedback and a 30-calendar-day performance improvement plan containing measurable objectives and weekly check-ins. If performance remains unsatisfactory, the company may terminate employment after HR review. For ordinary company-initiated separation of confirmed employees, the demo policy provides 30 calendar days of notice or fixed gross salary in lieu, subject to applicable requirements and the signed contract. Redundancy decisions require HR and leadership approval."),
            ("Misconduct and fair process", "Suspected serious misconduct, including fraud, violence, theft or deliberate disclosure of confidential information, is investigated by HR. The employee has an opportunity to respond before a final decision. Temporary suspension during investigation is not itself a finding of misconduct. Substantiated serious misconduct may result in dismissal, subject to the signed contract and applicable requirements. This document does not specify statutory severance calculations."),
            ("Handover and final settlement", "Before the last working day, complete a documented handover, return the laptop, access cards and other company assets, and submit outstanding expense claims. IT disables access at the end of the last working day or earlier if HR approves. Final settlement is targeted within 30 calendar days after the last working day, subject to applicable deadlines and completion of payroll checks. It includes unpaid earned salary, approved expenses and eligible accrued annual-leave encashment, less lawful deductions. HR confirms the amount; these PDFs contain no individual settlement figures."),
            ("Exit documents and insurance end date", "HR issues a relieving letter and experience letter after clearance. Group health insurance ends on the employee's last working day; continuation options must be checked directly with HR and the insurer. Exit interviews are optional. Contact hr@acme.example for offboarding questions and payroll@acme.example for settlement questions."),
        ]),
    ]),
}


def footer(canvas, doc):
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(42, 26, "ACME DIGITAL | FICTIONAL DEMO POLICIES | v1.0")
    canvas.drawRightString(A4[0] - 42, 26, f"Page {doc.page}")


def create_pdfs():
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#123c60")
    styles["Heading2"].textColor = colors.HexColor("#123c60")
    styles["BodyText"].fontSize = 10
    styles["BodyText"].leading = 14
    for filename, (title, sections) in HANDBOOKS.items():
        story = []
        for index, (section, topics) in enumerate(sections):
            if index:
                story.append(PageBreak())
            story += [Paragraph(title, styles["Title"]), Paragraph(section, styles["Heading2"]), Spacer(1, 10)]
            for heading, body in topics:
                story += [Paragraph(heading, styles["Heading3"]), Paragraph(body, styles["BodyText"]), Spacer(1, 6)]
        SimpleDocTemplate(str(PDF_DIR / filename), pagesize=A4,
                          rightMargin=42, leftMargin=42, topMargin=36,
                          bottomMargin=44).build(story, onFirstPage=footer, onLaterPages=footer)
        print(f"Created {PDF_DIR / filename}")


if __name__ == "__main__":
    create_pdfs()
