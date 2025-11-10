from flask import Flask, request, jsonify
import firebase_admin
from firebase_admin import credentials, firestore
from flask_cors import CORS


app = Flask(__name__)
CORS(app)


# 🔧 Initialize Firebase
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

@app.route("/chatbot", methods=["POST"])
def chatbot():
    user_input = request.json.get("message", "").lower()
    user_id = request.json.get("userId")

    response = "I'm not sure I understand that yet. You can ask me about your payroll, attendance, or leave."

    # 🎯 Payroll-related responses
    if "payroll" in user_input or "salary" in user_input or "net pay" in user_input:
        payroll_ref = db.collection("payroll").where("userId", "==", user_id).stream()
        payrolls = [doc.to_dict() for doc in payroll_ref]
        if payrolls:
            latest = sorted(payrolls, key=lambda x: x["cutoff"], reverse=True)[0]
            response = (
                f"Your latest net pay is ₱{latest['netPay']:.2f} for cutoff {latest['cutoff']}."
                "\nWould you like to view your payslip or see payroll history?"
            )
        else:
            response = "I couldn’t find any payroll records for you yet."

    # 🕒 Attendance-related responses
    elif "attendance" in user_input or "check in" in user_input:
        response = (
            "Your current attendance rate is 95% this month. ✅\n"
            "Would you like to see your daily time logs or check-in/out history?"
        )

    # 🌴 Leave-related responses
    elif "leave" in user_input:
        if "apply" in user_input:
            response = (
                "Sure! To apply for leave, please provide the following details:\n"
                "- Leave Type (Vacation / Sick / Emergency)\n"
                "- Start Date\n"
                "- End Date\n"
                "- Reason\n"
                "You can also attach a file if required for verification."
            )
        elif "status" in user_input or "track" in user_input:
            leave_ref = db.collection("leave_applications").where("userId", "==", user_id).stream()
            leaves = [doc.to_dict() for doc in leave_ref]
            if leaves:
                latest_leave = sorted(leaves, key=lambda x: x["date_applied"], reverse=True)[0]
                response = f"Your latest leave request ({latest_leave['type']}) is currently **{latest_leave['status']}**."
            else:
                response = "You don’t have any active leave requests right now."
        else:
            response = "Would you like to apply for leave or check the status of an existing request?"

    # 🧾 Government deduction and contribution info
    elif "deduction" in user_input or "sss" in user_input or "pagibig" in user_input or "philhealth" in user_input:
        response = (
            "Here are your standard deductions:\n"
            "• SSS Contribution: ₱800.00\n"
            "• PhilHealth: ₱300.00\n"
            "• Pag-IBIG: ₱100.00\n"
            "Would you like to see your total deductions for this cutoff?"
        )

    # 📊 HR-related inquiries
    elif "hr" in user_input or "human resource" in user_input:
        response = (
            "You can perform the following HR-related actions:\n"
            "- Apply or approve leave requests\n"
            "- View employee records\n"
            "- Check attendance summary\n"
            "- Generate reports\n"
            "Would you like me to show one of these?"
        )

    # 📈 Analytics or line graph suggestions
    elif "graph" in user_input or "analytics" in user_input or "report" in user_input:
        response = (
            "You can view various reports such as:\n"
            "• Payroll trends by month\n"
            "• Attendance rate trends\n"
            "• Leave frequency analytics\n"
            "Would you like to generate a graph for payroll or attendance?"
        )

    # 🗃 Archive and historical data
    elif "archive" in user_input or "old data" in user_input:
        response = (
            "Archived records include your past payrolls and leave applications.\n"
            "Would you like to retrieve your previous records?"
        )

    # 💡 Recommendations (system suggestions)
    elif "recommendation" in user_input or "suggest" in user_input:
        response = (
            "Here are some recommendations to improve employee management:\n"
            "1️⃣ Automate leave approvals based on available leave credits.\n"
            "2️⃣ Add employee performance tracking for payroll incentives.\n"
            "3️⃣ Integrate biometric or mobile attendance.\n"
            "4️⃣ Allow employees to download payslips and certificates directly in chat.\n"
            "Would you like me to explain one of these features?"
        )

    # Default fallback
    elif "help" in user_input or "menu" in user_input:
        response = (
            "You can ask me about:\n"
            "• Payroll details\n"
            "• Leave applications\n"
            "• Attendance logs\n"
            "• HR requests\n"
            "• Government deductions\n"
            "• Analytics and reports"
        )

    return jsonify({"reply": response})

if __name__ == "__main__":
    app.run(debug=True)
