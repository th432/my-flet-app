import flet as ft


def main(page: ft.Page):
  page.title = "برنامج السيطرة على الديون"
  page.vertical_alignment = ft.MainAxisAlignment.CENTER
  page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
  page.scroll = ft.ScrollMode.AUTO
  page.theme_mode = ft.ThemeMode.LIGHT

  # قوائم البيانات وتخزينها مؤقتاً
  creditors_data = []  # الدائنون (عليك)
  debtors_data = []  # المدينون (لك)

  # عناصر العرض (المجاميع)
  total_creditors_text = ft.Text(
      "0.0", size=18, weight=ft.FontWeight.BOLD, color="red"
  )
  total_debtors_text = ft.Text(
      "0.0", size=18, weight=ft.FontWeight.BOLD, color="green"
  )
  net_balance_text = ft.Text(
      "0.0", size=20, weight=ft.FontWeight.BOLD, color="blue"
  )

  # قوائم عرض الأسماء والمبالغ
  creditors_list_view = ft.ListView(expand=1, spacing=5, padding=10)
  debtors_list_view = ft.ListView(expand=1, spacing=5, padding=10)

  # حقول الإدخال للدائنين
  cred_name_input = ft.TextField(label="اسم الدائن", expand=2, height=40)
  cred_amount_input = ft.TextField(
      label="المبلغ", expand=1, height=40, keyboard_type=ft.KeyboardType.NUMBER
  )

  # حقول الإدخال للمدينين
  debt_name_input = ft.TextField(label="اسم المدين", expand=2, height=40)
  debt_amount_input = ft.TextField(
      label="المبلغ", expand=1, height=40, keyboard_type=ft.KeyboardType.NUMBER
  )

  # عناصر الفريم الرابع (التسديد)
  pay_type_dropdown = ft.Dropdown(
      label="نوع التسديد",
      options=[
          ft.dropdown.Option("دائن (تسديد دينه)"),
          ft.dropdown.Option("مدين (استلام منه)"),
      ],
      expand=1,
      height=40,
  )
  pay_name_input = ft.TextField(label="اسم الشخص", expand=2, height=40)
  pay_amount_input = ft.TextField(
      label="مبلغ التسديد",
      expand=1,
      height=40,
      keyboard_type=ft.KeyboardType.NUMBER,
  )

  # دالة تحديث الحسابات والمجاميع
  def update_totals():
    c_total = sum(item["amount"] for item in creditors_data)
    d_total = sum(item["amount"] for item in debtors_data)
    net = d_total - c_total

    total_creditors_text.value = f"{c_total:,.2f}"
    total_debtors_text.value = f"{d_total:,.2f}"
    net_balance_text.value = f"{net:,.2f}"

    if net > 0:
      net_balance_text.color = "green"
    elif net < 0:
      net_balance_text.color = "red"
    else:
      net_balance_text.color = "blue"

    page.update()

  # دالة تحديث قوائم العرض
  def refresh_views():
    creditors_list_view.controls.clear()
    for item in creditors_data:
      creditors_list_view.controls.append(
          ft.Row(
              [
                  ft.Text(item["name"], expand=2),
                  ft.Text(f"{item['amount']:,.2f}", expand=1, color="red"),
              ],
              alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
          )
      )

    debtors_list_view.controls.clear()
    for item in debtors_data:
      debtors_list_view.controls.append(
          ft.Row(
              [
                  ft.Text(item["name"], expand=2),
                  ft.Text(f"{item['amount']:,.2f}", expand=1, color="green"),
              ],
              alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
          )
      )
    update_totals()

  # إضافة دائن جديد
  def add_creditor(e):
    if cred_name_input.value and cred_amount_input.value:
      try:
        amount = float(cred_amount_input.value)
        creditors_data.append({
            "name": cred_name_input.value.strip(),
            "amount": amount,
        })
        cred_name_input.value = ""
        cred_amount_input.value = ""
        refresh_views()
      except ValueError:
        pass

  # إضافة مدين جديد
  def add_debtor(e):
    if debt_name_input.value and debt_amount_input.value:
      try:
        amount = float(debt_amount_input.value)
        debtors_data.append({
            "name": debt_name_input.value.strip(),
            "amount": amount,
        })
        debt_name_input.value = ""
        debt_amount_input.value = ""
        refresh_views()
      except ValueError:
        pass

  # دالة تنفيذ التسديد للفريم الرابع (مع تحسين البحث)
  def process_payment(e):
    if (
        pay_type_dropdown.value
        and pay_name_input.value
        and pay_amount_input.value
    ):
      try:
        pay_amount = float(pay_amount_input.value)
        target_name = pay_name_input.value.strip().lower()

        found = False
        if pay_type_dropdown.value == "دائن (تسديد دينه)":
          for item in creditors_data:
            # مطابقة مرنة بغض النظر عن حالة الأحرف أو المسافات الزائدة
            if item["name"].lower() == target_name:
              item["amount"] -= pay_amount
              if item["amount"] <= 0:
                creditors_data.remove(item)
              found = True
              break
        else:
          for item in debtors_data:
            if item["name"].lower() == target_name:
              item["amount"] -= pay_amount
              if item["amount"] <= 0:
                debtors_data.remove(item)
              found = True
              break

        if found:
          pay_name_input.value = ""
          pay_amount_input.value = ""
          refresh_views()
      except ValueError:
        pass

  # --- تصميم الفريم الأول: الدائنون ---
  creditors_frame = ft.Container(
      content=ft.Column([
          ft.Text(
              "الدائنون (مبالغ عليك)",
              size=16,
              weight=ft.FontWeight.BOLD,
              color="red",
          ),
          ft.Row([cred_name_input, cred_amount_input]),
          ft.Button("إضافة دائن", on_click=add_creditor),
          ft.Divider(),
          ft.Container(
              content=creditors_list_view,
              height=150,
              border=ft.Border.all(1, ft.Colors.OUTLINE),
              border_radius=5,
          ),
      ]),
      padding=15,
      border=ft.Border.all(1, "red"),
      border_radius=10,
      expand=1,
  )

  # --- تصميم الفريم الثاني: المدينون ---
  debtors_frame = ft.Container(
      content=ft.Column([
          ft.Text(
              "المدينون (مبالغ لك)",
              size=16,
              weight=ft.FontWeight.BOLD,
              color="green",
          ),
          ft.Row([debt_name_input, debt_amount_input]),
          ft.Button("إضافة مدين", on_click=add_debtor),
          ft.Divider(),
          ft.Container(
              content=debtors_list_view,
              height=150,
              border=ft.Border.all(1, ft.Colors.OUTLINE),
              border_radius=5,
          ),
      ]),
      padding=15,
      border=ft.Border.all(1, "green"),
      border_radius=10,
      expand=1,
  )

  # --- تصميم الفريم الرابع: التسديد ---
  payment_frame = ft.Container(
      content=ft.Column([
          ft.Text(
              "قسم التسديد (خصم المبالغ)",
              size=16,
              weight=ft.FontWeight.BOLD,
              color="orange",
          ),
          ft.Row([pay_type_dropdown, pay_name_input, pay_amount_input]),
          ft.Button("تنفيذ التسديد", on_click=process_payment),
      ]),
      padding=15,
      border=ft.Border.all(1, "orange"),
      border_radius=10,
  )

  # --- تصميم الفريم الثالث: المجموع ---
  summary_frame = ft.Container(
      content=ft.Column([
          ft.Text(
              "ملخص المجموع العام",
              size=18,
              weight=ft.FontWeight.BOLD,
              color="blue",
          ),
          ft.Divider(),
          ft.Row(
              [
                  ft.Text("إجمالي الديون (عليك):", size=16),
                  total_creditors_text,
              ],
              alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
          ),
          ft.Row(
              [
                  ft.Text("إجمالي المستحقات (لك):", size=16),
                  total_debtors_text,
              ],
              alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
          ),
          ft.Divider(),
          ft.Row(
              [
                  ft.Text(
                      "الصافي (الوضع المالي):",
                      size=16,
                      weight=ft.FontWeight.BOLD,
                  ),
                  net_balance_text,
              ],
              alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
          ),
      ]),
      padding=15,
      border=ft.Border.all(2, "blue"),
      border_radius=10,
      bgcolor=ft.Colors.BLUE_50,
  )

  # التخطيط العام للصفحة
  page.add(
      ft.Text("برنامج إدارة ومتابعة الديون", size=22, weight=ft.FontWeight.BOLD),
      ft.Row(
          [creditors_frame, debtors_frame],
          spacing=20,
          alignment=ft.MainAxisAlignment.CENTER,
      ),
      ft.Divider(height=10),
      payment_frame,
      ft.Divider(height=10),
      summary_frame,
  )


ft.app(target=main)