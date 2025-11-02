#!/usr/bin/env python3

from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    RTL_SUPPORT = True
except ImportError:
    RTL_SUPPORT = False
    print("⚠️  Warning: arabic_reshaper and python-bidi not installed.")
    print("Install them for proper Arabic text rendering:")
    print("pip install arabic-reshaper python-bidi")


def reshape_arabic(text):
    """Reshape Arabic text for proper RTL display in PDF."""
    if RTL_SUPPORT:
        reshaped_text = arabic_reshaper.reshape(text)
        bidi_text = get_display(reshaped_text)
        return bidi_text
    else:
        return text


def calculate_weekly_rate(total_hours, completed_hours, end_date):
    """
    Calculate the required weekly study rate to complete the course by the deadline.

    Args:
        total_hours: Total estimated hours for the project
        completed_hours: Hours already completed
        end_date: Target completion date (datetime object)

    Returns:
        Dictionary with planning details
    """
    remaining_hours = total_hours - completed_hours
    today = datetime.now()
    days_remaining = (end_date - today).days
    weeks_remaining = days_remaining / 7

    if days_remaining <= 0:
        return {
            'status': 'deadline_passed',
            'message': 'The deadline has already passed!'
        }

    if remaining_hours <= 0:
        return {
            'status': 'completed',
            'message': 'You have already completed the course!'
        }

    weekly_rate = remaining_hours / weeks_remaining
    daily_rate = remaining_hours / days_remaining
    progress_percentage = (completed_hours / total_hours) * 100

    return {
        'status': 'active',
        'total_hours': total_hours,
        'completed_hours': completed_hours,
        'remaining_hours': remaining_hours,
        'progress_percentage': progress_percentage,
        'days_remaining': days_remaining,
        'weeks_remaining': weeks_remaining,
        'weekly_rate': weekly_rate,
        'daily_rate': daily_rate
    }


def print_plan(result, course_name):
    """Print the study plan in a readable format."""
    print("\n" + "="*60)
    print(f"{course_name.upper()} COURSE COMPLETION PLAN")
    print("="*60)

    if result['status'] == 'deadline_passed':
        print(f"\n⚠️  {result['message']}")
        return

    if result['status'] == 'completed':
        print(f"\n🎉 {result['message']}")
        return

    print(f"\n📊 PROGRESS OVERVIEW:")
    print(f"   Total Project Hours: {result['total_hours']:.1f} hr")
    print(f"   Completed Hours: {result['completed_hours']:.1f} hr")
    print(f"   Remaining Hours: {result['remaining_hours']:.1f} hr")
    print(f"   Progress: {result['progress_percentage']:.1f}%")
    print(f"   Progress Bar: [{'#' * int(result['progress_percentage']/5)
                               }{'-' * (20 - int(result['progress_percentage']/5))}]")

    print(f"\n⏰ TIME REMAINING:")
    print(f"   Days until deadline: {result['days_remaining']} days")
    print(f"   Weeks until deadline: {result['weeks_remaining']:.1f} weeks")

    print(f"\n📅 REQUIRED STUDY RATE:")
    print(f"   Hours per week: {result['weekly_rate']:.2f} hr/week")
    print(f"   Hours per day: {result['daily_rate']:.2f} hr/day")

    # Provide recommendations
    print(f"\n💡 RECOMMENDATIONS:")
    if result['weekly_rate'] > 20:
        print("   ⚠️  The required weekly rate is quite high!")
        print("   Consider extending your deadline if possible.")
    elif result['weekly_rate'] > 15:
        print("   ⚠️  The pace is challenging but achievable.")
        print("   Stay focused and maintain consistency!")
    elif result['weekly_rate'] > 10:
        print("   ✓ The pace is moderate and manageable.")
        print("   Stick to your schedule and you'll be fine!")
    else:
        print("   ✓ The pace is comfortable!")
        print("   You have plenty of time to complete the course.")

    print("\n" + "="*60 + "\n")


def create_arabic_pdf(result, course_name, end_date, filename="course_plan_report.pdf"):
    """
    Create an Arabic PDF report of the study plan.

    Args:
        result: Dictionary with planning details
        course_name: Name of the course
        end_date: Target completion date
        filename: Output PDF filename
    """
    if not RTL_SUPPORT:
        print("\n❌ Cannot create Arabic PDF without RTL support libraries.")
        print("Install them with: pip install arabic-reshaper python-bidi")
        return

    try:
        # Try to register Arabic font
        try:
            # Try different common Arabic font paths
            font_paths = [
                '/usr/share/fonts/noto/NotoNaskhArabic-Regular.ttf',  # Linux

            ]

            font_registered = False
            for font_path in font_paths:
                if os.path.exists(font_path):
                    pdfmetrics.registerFont(TTFont('ArabicFont', font_path))
                    font_registered = True
                    print(f"✓ Using font: {font_path}")
                    break

            if not font_registered:
                print(
                    "⚠️  Warning: Arabic font not found. Using default font (Arabic may not display correctly).")
                arabic_font = 'Helvetica'
            else:
                arabic_font = 'ArabicFont'
        except Exception as e:
            arabic_font = 'Helvetica'
            print(f"⚠️  Warning: Could not register Arabic font: {e}")

        # Create PDF
        c = canvas.Canvas(filename, pagesize=A4)
        width, height = A4

        # Title
        c.setFont(arabic_font, 20)
        title = reshape_arabic(f"خطة إنهاء دورة {course_name}")
        c.drawRightString(width - 2*cm, height - 3*cm, title)

        # Date
        c.setFont(arabic_font, 12)
        date_str = datetime.now().strftime("%d-%m-%Y")
        date_text = reshape_arabic(f"تاريخ التقرير: {date_str}")
        c.drawRightString(width - 2*cm, height - 4*cm, date_text)

        y_position = height - 6*cm

        if result['status'] == 'deadline_passed':
            c.setFont(arabic_font, 14)
            text = reshape_arabic("الموعد النهائي قد انتهى!")
            c.drawRightString(width - 2*cm, y_position, text)
        elif result['status'] == 'completed':
            c.setFont(arabic_font, 14)
            text = reshape_arabic("لقد أكملت الدورة!")
            c.drawRightString(width - 2*cm, y_position, text)
        else:
            # Progress Overview Section
            c.setFont(arabic_font, 16)
            text = reshape_arabic("نظرة عامة على التقدم")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 1*cm

            c.setFont(arabic_font, 12)
            text = reshape_arabic(f"إجمالي ساعات المشروع: {
                                  result['total_hours']:.1f} ساعة")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 0.7*cm

            text = reshape_arabic(f"الساعات المكتملة: {
                                  result['completed_hours']:.1f} ساعة")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 0.7*cm

            text = reshape_arabic(f"الساعات المتبقية: {
                                  result['remaining_hours']:.1f} ساعة")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 0.7*cm

            text = reshape_arabic(
                f"نسبة الإنجاز: {result['progress_percentage']:.1f}%")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 1*cm

            # Progress bar
            bar_width = 10*cm
            bar_height = 0.5*cm
            bar_x = width - 2*cm - bar_width
            c.setStrokeColor(colors.black)
            c.setLineWidth(1)
            c.rect(bar_x, y_position, bar_width, bar_height)

            # Fill progress
            fill_width = bar_width * (result['progress_percentage'] / 100)
            c.setFillColor(colors.green)
            c.rect(bar_x, y_position, fill_width, bar_height, fill=1, stroke=0)
            y_position -= 1.5*cm

            # Time Remaining Section
            c.setFillColor(colors.black)
            c.setFont(arabic_font, 16)
            text = reshape_arabic("الوقت المتبقي")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 1*cm

            c.setFont(arabic_font, 12)
            text = reshape_arabic(f"الأيام حتى الموعد النهائي: {
                                  result['days_remaining']} يوم")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 0.7*cm

            text = reshape_arabic(f"الأسابيع حتى الموعد النهائي: {
                                  result['weeks_remaining']:.1f} أسبوع")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 0.7*cm

            text = reshape_arabic(f"الموعد النهائي المستهدف: {
                                  end_date.strftime('%d-%m-%Y')}")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 1.5*cm

            # Required Study Rate Section
            c.setFont(arabic_font, 16)
            text = reshape_arabic("معدل الدراسة المطلوب")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 1*cm

            c.setFont(arabic_font, 12)
            text = reshape_arabic(f"ساعات في الأسبوع: {
                                  result['weekly_rate']:.2f} ساعة/أسبوع")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 0.7*cm

            text = reshape_arabic(
                f"ساعات في اليوم: {result['daily_rate']:.2f} ساعة/يوم")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 1.5*cm

            # Recommendations Section
            c.setFont(arabic_font, 16)
            text = reshape_arabic("التوصيات")
            c.drawRightString(width - 2*cm, y_position, text)
            y_position -= 1*cm

            c.setFont(arabic_font, 11)
            if result['weekly_rate'] > 20:
                text = reshape_arabic("المعدل الأسبوعي المطلوب مرتفع جداً!")
                c.drawRightString(width - 2*cm, y_position, text)
                y_position -= 0.6*cm
                text = reshape_arabic("فكر في تمديد الموعد النهائي إن أمكن.")
                c.drawRightString(width - 2*cm, y_position, text)
            elif result['weekly_rate'] > 15:
                text = reshape_arabic("الوتيرة صعبة ولكنها قابلة للتحقيق.")
                c.drawRightString(width - 2*cm, y_position, text)
                y_position -= 0.6*cm
                text = reshape_arabic("ابق مركزاً وحافظ على الاستمرارية!")
                c.drawRightString(width - 2*cm, y_position, text)
            elif result['weekly_rate'] > 10:
                text = reshape_arabic("الوتيرة معتدلة وقابلة للإدارة.")
                c.drawRightString(width - 2*cm, y_position, text)
                y_position -= 0.6*cm
                text = reshape_arabic("التزم بجدولك وستكون بخير!")
                c.drawRightString(width - 2*cm, y_position, text)
            else:
                text = reshape_arabic("الوتيرة مريحة!")
                c.drawRightString(width - 2*cm, y_position, text)
                y_position -= 0.6*cm
                text = reshape_arabic("لديك متسع من الوقت لإكمال الدورة.")
                c.drawRightString(width - 2*cm, y_position, text)

        # Footer
        c.setFont(arabic_font, 10)
        text = reshape_arabic("تم إنشاؤه بواسطة: مخطط الدورات الدراسية")
        c.drawRightString(width - 2*cm, 2*cm, text)
        text = reshape_arabic("حظ سعيد في دراستك!")
        c.drawRightString(width - 2*cm, 1.5*cm, text)

        c.save()
        print(f"\n✅ Arabic PDF report saved as: {filename}")

    except Exception as e:
        print(f"\n❌ Error creating PDF: {e}")
        import traceback
        traceback.print_exc()
        print("Make sure you have all required libraries installed:")
        print("pip install reportlab arabic-reshaper python-bidi")


def main():
    """Main function to run the course planner."""
    print("\n🎓 COURSE TIME PLANNER & PROGRESS TRACKER")
    print("-" * 60)

    # Get course name
    course_name = input("\nEnter course name: ").strip()
    if not course_name:
        course_name = "My Course"

    # Get total hours
    total_hours = float(input("Enter total project hours: "))

    # Get completed hours
    completed_hours = float(input("Enter hours already completed: "))

    # Get target end date
    print("\nEnter your target completion date:")
    date_input = input("Format (YYYY-MM-DD): ").strip()

    try:
        end_date = datetime.strptime(date_input, "%Y-%m-%d")

        # Calculate and display the plan
        result = calculate_weekly_rate(total_hours, completed_hours, end_date)
        print_plan(result, course_name)

        # Ask if user wants PDF report
        if result['status'] == 'active' or result['status'] == 'completed' or result['status'] == 'deadline_passed':
            create_pdf = input(
                "Generate Arabic PDF report? (y/n): ").strip().lower()
            if create_pdf == 'y':
                # Suggest filename
                safe_course_name = "".join(
                    c for c in course_name if c.isalnum() or c in (' ', '-', '_')).strip()
                safe_course_name = safe_course_name.replace(' ', '_')
                suggested_filename = f"{safe_course_name}_report.pdf"

                custom_filename = input(f"PDF filename (press Enter for '{
                                        suggested_filename}'): ").strip()
                if not custom_filename:
                    custom_filename = suggested_filename
                if not custom_filename.endswith('.pdf'):
                    custom_filename += '.pdf'

                create_arabic_pdf(result, course_name,
                                  end_date, custom_filename)

        # Ask if user wants to try another deadline
        while True:
            retry = input(
                "\nTry a different deadline? (y/n): ").strip().lower()
            if retry != 'y':
                break

            date_input = input("Enter new target date (YYYY-MM-DD): ").strip()
            end_date = datetime.strptime(date_input, "%Y-%m-%d")
            result = calculate_weekly_rate(
                total_hours, completed_hours, end_date)
            print_plan(result, course_name)

            if result['status'] == 'active' or result['status'] == 'completed' or result['status'] == 'deadline_passed':
                create_pdf = input(
                    "Generate Arabic PDF report? (y/n): ").strip().lower()
                if create_pdf == 'y':
                    safe_course_name = "".join(
                        c for c in course_name if c.isalnum() or c in (' ', '-', '_')).strip()
                    safe_course_name = safe_course_name.replace(' ', '_')
                    suggested_filename = f"{safe_course_name}_report.pdf"

                    custom_filename = input(f"PDF filename (press Enter for '{
                                            suggested_filename}'): ").strip()
                    if not custom_filename:
                        custom_filename = suggested_filename
                    if not custom_filename.endswith('.pdf'):
                        custom_filename += '.pdf'

                    create_arabic_pdf(result, course_name,
                                      end_date, custom_filename)

        print(f"\nGood luck with your {course_name} course! 📚")

    except ValueError as e:
        print(f"\n❌ Invalid input! {e}")
        print("Please use YYYY-MM-DD format for dates.")


if __name__ == "__main__":
    main()
