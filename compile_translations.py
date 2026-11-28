"""
Pure Python .po to .mo compiler for GuRuKuL शिक्षा.
Fixed header newlines so gettext.py parses charset correctly.
Includes Phase 01 authentication, role-based access, and password reset strings.
"""

import os
import struct


def po_to_mo(po_path, mo_path):
    messages = {}
    current_msgid = None
    current_msgstr = None
    state = None

    if not os.path.exists(po_path):
        print(f"File not found: {po_path}")
        return

    with open(po_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line.startswith('#') or not line:
                continue
            if line.startswith('msgid '):
                if current_msgid is not None and current_msgstr is not None:
                    messages[current_msgid] = current_msgstr
                current_msgid = line[6:].strip('"')
                current_msgstr = None
                state = 'msgid'
            elif line.startswith('msgstr '):
                current_msgstr = line[7:].strip('"')
                state = 'msgstr'
            elif line.startswith('"') and line.endswith('"'):
                content = line[1:-1]
                content = content.encode('utf-8').decode('unicode_escape')
                if state == 'msgid':
                    current_msgid += content
                elif state == 'msgstr':
                    current_msgstr += content

        if current_msgid is not None and current_msgstr is not None:
            messages[current_msgid] = current_msgstr

    if "" not in messages:
        messages[""] = "Content-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 8bit\n"
    else:
        header = messages[""]
        if "charset=" not in header:
            messages[""] = "Content-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 8bit\n" + header

    sorted_msgids = sorted(messages.keys())
    count = len(sorted_msgids)

    ids_bytes = [m.encode('utf-8') + b'\x00' for m in sorted_msgids]
    strs_bytes = [messages[m].encode('utf-8') + b'\x00' for m in sorted_msgids]

    keystart = 7 * 4 + 16 * count
    valuestart = keystart + sum(len(b) for b in ids_bytes)

    keyoffsets = []
    current_offset = keystart
    for b in ids_bytes:
        keyoffsets.append((len(b) - 1, current_offset))
        current_offset += len(b)

    valueoffsets = []
    current_offset = valuestart
    for b in strs_bytes:
        valueoffsets.append((len(b) - 1, current_offset))
        current_offset += len(b)

    os.makedirs(os.path.dirname(mo_path), exist_ok=True)
    with open(mo_path, 'wb') as f:
        f.write(struct.pack('Iiiiiii',
            0x950412de,
            0,
            count,
            7 * 4,
            7 * 4 + count * 8,
            0,
            0
        ))

        for length, offset in keyoffsets:
            f.write(struct.pack('ii', length, offset))

        for length, offset in valueoffsets:
            f.write(struct.pack('ii', length, offset))

        for b in ids_bytes:
            f.write(b)

        for b in strs_bytes:
            f.write(b)

    print(f"✓ Successfully compiled {count} entries to {mo_path}")


def create_po_files():
    en_translations = [
        ('गृहपृष्ठ', 'Home'),
        ('पाठ्यक्रमहरू', 'Courses'),
        ('परीक्षाहरू', 'Examinations'),
        ('ड्यासबोर्ड', 'Dashboard'),
        ('लग-इन', 'Login'),
        ('दर्ता हुनुहोस्', 'Register'),
        ('विद्यार्थी दर्ता', 'Student Registration'),
        ('नयाँ खाता दर्ता', 'Register New Account'),
        ('मेरो ड्यासबोर्ड', 'My Dashboard'),
        ('भर्ना भएका पाठ्यक्रम', 'Enrolled Courses'),
        ('परीक्षा नतिजाहरू', 'Exam Results'),
        ('मेरो प्रोफाइल', 'My Profile'),
        ('लग-आउट', 'Logout'),
        ('लग-आउट गर्नुहोस्', 'Log Out'),
        ('हाम्रो बारेमा', 'About Us'),
        ('सम्पर्क', 'Contact'),
        ('सूचना तथा तालिका', 'Notices & Routines'),
        ('सबै पाठ्यक्रमहरू', 'All Courses'),
        ('उपलब्ध पाठ्यक्रमहरू', 'Available Courses'),
        ('अनलाइन परीक्षाहरू', 'Online Exams'),
        ('परीक्षा सुरु गर्नुहोस्', 'Start Exam'),
        ('परीक्षा बुझाउनुहोस्', 'Submit Exam'),
        ('अध्ययन गर्नुहोस्', 'Study Now'),
        ('नयाँ खाता दर्ता गर्नुहोस्', 'Create New Account'),
        ('पासवर्ड', 'Password'),
        ('इमेल ठेगाना', 'Email Address'),
        ('पहिलो नाम', 'First Name'),
        ('थर (Last Name)', 'Last Name'),
        ('प्रयोगकर्ता नाम (Username)', 'Username'),
        ('भूमिका (Role)', 'Role'),
        ('कक्षा / संस्था', 'Class / Institution'),
        ('मोबाइल नम्बर', 'Mobile Number'),
        ('खाता सिर्जना गर्नुहोस्', 'Create Account'),
        ('पहिले नै खाता छ?', 'Already have an account?'),
        ('यहाँ लग-इन गर्नुहोस्', 'Login here'),
        ('नयाँ हुनुहुन्छ?', 'New user?'),
        ('नयाँ खाता खोल्नुहोस्', 'Register new account'),
        ('पासवर्ड बिर्सनुभयो?', 'Forgot Password?'),
        ('पासवर्ड रिसेट गर्नुहोस्', 'Reset Password'),
        ('आफ्नो दर्ता गरिएको इमेल ठेगाना प्रविष्ट गर्नुहोस्, हामी पासवर्ड रिसेट लिंक पठाउनेछौँ।', 'Enter your registered email address and we will send password reset instructions.'),
        ('रिसेट लिंक पठाउनुहोस्', 'Send Reset Link'),
        ('लग-इन पृष्ठमा फर्कनुहोस्', 'Back to Login'),
        ('इमेल पठाइयो', 'Email Sent'),
        ('रिसेट निर्देशनहरू पठाइयो!', 'Reset Instructions Sent!'),
        ('यदि तपाईंले प्रविष्ट गर्नुभएको इमेल हाम्रो प्रणालीमा दर्ता छ भने, केही बेरमा पासवर्ड रिसेट निर्देशनहरू प्राप्त हुनेछ। कृपया आफ्नो इनबक्स वा स्पाम फोल्डर जाँच गर्नुहोस्।', 'If the email you entered is registered in our system, you will receive reset instructions shortly. Please check your inbox or spam folder.'),
        ('लग-इनमा फर्कनुहोस्', 'Return to Login'),
        ('नयाँ पासवर्ड सेट गर्नुहोस्', 'Set New Password'),
        ('कृपया आफ्नो खाताको लागि सुरक्षित नयाँ पासवर्ड प्रविष्ट गर्नुहोस्।', 'Please enter a secure new password for your account.'),
        ('नयाँ पासवर्ड', 'New Password'),
        ('नयाँ पासवर्ड पुनः पुष्टि', 'Confirm New Password'),
        ('पासवर्ड परिवर्तन गर्नुहोस्', 'Change Password'),
        ('अवैध वा म्याद सकिएको लिंक', 'Invalid or Expired Link'),
        ('यो पासवर्ड रिसेट लिंक अमान्य भइसकेको छ वा पहिले नै प्रयोग भइसकेको छ।', 'This password reset link is invalid or has already been used.'),
        ('नयाँ रिसेट लिंक अनुरोध गर्नुहोस्', 'Request New Reset Link'),
        ('पासवर्ड परिवर्तन सफल', 'Password Changed Successfully'),
        ('पासवर्ड सफलतापूर्वक परिवर्तन भयो!', 'Password changed successfully!'),
        ('तपाईंको नयाँ पासवर्ड सक्रिय भएको छ। अब तपाईं नयाँ पासवर्ड प्रयोग गरी लग-इन गर्न सक्नुहुन्छ।', 'Your new password is now active. You may now log in with your new password.'),
        ('अहिले लग-इन गर्नुहोस्', 'Log In Now'),
        ('मेनु', 'Menu'),
        ('बधाई छ! तपाईं उत्तीर्ण हुनुभएको छ।', 'Congratulations! You have passed.'),
        ('पुनः प्रयास आवश्यक छ (Needs Improvement)', 'Needs Improvement'),
        ('प्राप्ताङ्क', 'Score Obtained'),
        ('प्रतिशत (Percentage)', 'Percentage'),
        ('लागेको समय', 'Time Taken'),
        ('पुनः परीक्षा दिनुहोस् (Retake)', 'Retake Exam'),
        ('ड्यासबोर्डमा जानुहोस्', 'Go to Dashboard'),
        ('विस्तृत उत्तर समीक्षा तथा व्याख्या (Answer Review)', 'Detailed Answer Review & Explanations'),
        ('सही उत्तर (+1)', 'Correct Answer (+1)'),
        ('गलत उत्तर', 'Incorrect Answer'),
        ('उत्तर नदिएको (Unattempted)', 'Unattempted'),
        ('प्राप्त अङ्क:', 'Marks Awarded:'),
        ('समाधान तथा व्याख्या (Explanation):', 'Solution & Explanation:'),
        ('प्रश्न प्यालेट (Question Palette)', 'Question Palette'),
        ('उत्तर दिइएको (Answered)', 'Answered'),
        ('बाँकी प्रश्न (Unanswered)', 'Unanswered'),
        ('बाँकी समय:', 'Time Remaining:'),
        ('शीघ्र पहुँच', 'Quick Access'),
        ('शैक्षिक कार्यक्रमहरू', 'Academic Programs'),
        ('सम्पर्क तथा सहयोग', 'Contact & Support'),
        ('सर्वाधिकार सुरक्षित।', 'All Rights Reserved.'),
        ('खोज्नुहोस्', 'Search'),
        ('पाठ्यक्रम वा विषय खोज्नुहोस्...', 'Search courses or subjects...'),
        ('विधा:', 'Category:'),
        ('सबै', 'All'),
        ('अभ्यास (Practice)', 'Practice'),
        ('नमुना (Mock)', 'Mock Test'),
        ('आवधिक (Term)', 'Term Exam'),
        ('विवरण हेर्नुहोस्', 'View Details'),
        ('विवरण तथा परीक्षा', 'Details & Exam'),
        ('मिनेट', 'Minutes'),
        ('प्रश्न', 'Questions'),
        ('प्रश्नहरू', 'Questions'),
        ('हप्ता', 'Weeks'),
        ('विषय', 'Subjects'),
        ('विषयहरू', 'Subjects'),
        ('शिक्षक:', 'Instructor:'),
        ('अवधि:', 'Duration:'),
        ('विषयहरू:', 'Subjects:'),
        ('निःशुल्क भर्ना हुनुहोस् (Enroll)', 'Enroll for Free'),
        ('भर्ना हुन लग-इन गर्नुहोस्', 'Login to Enroll'),
        ('पाठ्यक्रम तथा अध्ययन सामग्री (Curriculum)', 'Curriculum & Study Materials'),
        ('इकाई / अध्याय', 'Units / Chapters'),
        ('सम्बन्धित परीक्षाहरू', 'Related Examinations'),
        ('परीक्षा दिनुहोस्', 'Take Exam'),
        ('डाउनलोड गर्नुहोस् (PDF)', 'Download PDF'),
        ('पाठ्यक्रममा फर्कनुहोस्', 'Back to Course'),
        ('मेरा भर्ना भएका पाठ्यक्रमहरू', 'My Enrolled Courses'),
        ('थप पाठ्यक्रम खोज्नुहोस्', 'Explore More Courses'),
        ('प्रगति (Progress)', 'Progress'),
        ('अध्ययन जारी राख्नुहोस्', 'Continue Learning'),
        ('अनलाइन परीक्षाहरू (Online Examinations)', 'Online Examinations'),
        ('कुल समय', 'Total Duration'),
        ('कुल प्रश्नहरू', 'Total Questions'),
        ('उत्तीर्णाङ्क (Pass %)', 'Pass Mark %'),
        ('नेगेटिभ मार्किङ', 'Negative Marking'),
        ('महत्वपूर्ण निर्देशनहरू (Exam Instructions):', 'Important Exam Instructions:'),
        ('अहिले परीक्षा सुरु गर्नुहोस् (Start Exam Now)', 'Start Exam Now'),
        ('तपाईंका अघिल्ला नतिजा', 'Your Previous Attempts'),
        ('उत्तीर्ण (Passed)', 'Passed'),
        ('अनुत्तीर्ण (Failed)', 'Failed'),
        ('नतिजा समीक्षा हेर्नुहोस्', 'View Result Review'),
        ('सम्पूर्ण परीक्षा सम्पन्न गरी बुझाउनुहोस्', 'Complete & Submit Exam'),
        ('मेरो परीक्षा नतिजा इतिहास', 'My Examination History'),
        ('परीक्षाको नाम', 'Exam Title'),
        ('पाठ्यक्रम', 'Course'),
        ('मिति', 'Date'),
        ('स्थिति', 'Status'),
        ('कार्य', 'Action'),
        ('नतिजा हेर्नुहोस्', 'View Result'),
        ('नयाँ परीक्षा दिनुहोस्', 'Take New Exam'),
        ('मेरो प्रोफाइल र सेटिङ्स', 'My Profile & Settings'),
        ('परिवर्तनहरू सुरक्षित गर्नुहोस्', 'Save Changes'),
        ('रद्द गर्नुहोस्', 'Cancel'),
        ('दर्ता मिति:', 'Joined Date:'),
        ('विद्यार्थी आईडी:', 'Student ID:'),
        ('अन्तिम लग-इन:', 'Last Login:'),
        ('नमस्ते,', 'Hello,'),
        ('सक्रिय कक्षाहरू', 'Active Courses'),
        ('सम्पन्न परीक्षाहरू', 'Exams Completed'),
        ('अभ्यास तथा नमुना टेस्ट', 'Practice & Mock Tests'),
        ('औसत प्राप्ताङ्क (Average)', 'Average Score'),
        ('समग्र प्रदर्शन', 'Overall Performance'),
        ('उत्तीर्ण दर (Pass Rate)', 'Pass Rate'),
        ('सफलता दर', 'Success Rate'),
        ('परीक्षा प्रगति तथा नतिजा ग्राफ (Chart.js)', 'Exam Progress & Results Graph (Chart.js)'),
        ('आगामी परीक्षाहरू', 'Upcoming Examinations'),
        ('मेरा सक्रिय पाठ्यक्रमहरू', 'My Active Courses'),
        ('पढ्नुहोस्', 'Learn'),
        ('सबै हेर्नुहोस्', 'View All'),
        ('सबै सूचना', 'All Notices'),
        ('सूचना तथा शैक्षिक तालिका (Announcements & Routines)', 'Announcements & Academic Routines'),
        ('परीक्षा तालिका, नतिजा प्रकाशन तथा संस्थागत घोषणाहरू', 'Exam routines, result announcements and updates'),
        ('परीक्षा सूचना', 'Exam Notices'),
        ('तालिका (Routines)', 'Routines'),
        ('सामान्य', 'General'),
        ('हाम्रो दृष्टिकोण (Vision)', 'Our Vision'),
        ('मुख्य विशेषताहरू', 'Key Features'),
        ('सम्पर्क गर्नुहोस्', 'Contact Us'),
        ('कार्यालय ठेगाना', 'Office Address'),
        ('इमेल सम्पर्क', 'Email Contact'),
        ('तपाईंको नाम', 'Your Name'),
        ('पुरा नाम', 'Full Name'),
        ('विषय', 'Subject'),
        ('सन्देशको विषय', 'Subject of message'),
        ('सन्देश', 'Message'),
        ('तपाईंको सन्देश यहाँ लेख्नुहोस्...', 'Write your message here...'),
        ('सन्देश पठाउनुहोस्', 'Send Message'),
    ]

    en_po_lines = [
        'msgid ""',
        'msgstr ""',
        '"Content-Type: text/plain; charset=utf-8\\n"',
        '"Content-Transfer-Encoding: 8bit\\n"',
        '',
    ]
    for mid, mstr in en_translations:
        en_po_lines.append(f'msgid "{mid}"')
        en_po_lines.append(f'msgstr "{mstr}"')
        en_po_lines.append('')

    en_po_path = os.path.join('locale', 'en', 'LC_MESSAGES', 'django.po')
    en_mo_path = os.path.join('locale', 'en', 'LC_MESSAGES', 'django.mo')
    with open(en_po_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(en_po_lines))

    po_to_mo(en_po_path, en_mo_path)

    ne_po_lines = [
        'msgid ""',
        'msgstr ""',
        '"Content-Type: text/plain; charset=utf-8\\n"',
        '"Content-Transfer-Encoding: 8bit\\n"',
        '',
    ]
    for mid, _ in en_translations:
        ne_po_lines.append(f'msgid "{mid}"')
        ne_po_lines.append(f'msgstr "{mid}"')
        ne_po_lines.append('')

    ne_po_path = os.path.join('locale', 'ne', 'LC_MESSAGES', 'django.po')
    ne_mo_path = os.path.join('locale', 'ne', 'LC_MESSAGES', 'django.mo')
    with open(ne_po_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(ne_po_lines))

    po_to_mo(ne_po_path, ne_mo_path)


if __name__ == '__main__':
    create_po_files()
