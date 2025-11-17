# -*- coding: utf-8 -*-
import threading
import time
import queue
import random

# ==================== QuestionBank ====================
class QuestionBank:
    def __init__(self):
        # THAY ĐỔI: Thêm ID duy nhất cho mỗi câu hỏi
        self.questions = [
            {"id": 101, "question": "1 + 1 = ?", "options": ["A. 1", "B. 2", "C. 3", "D. 4"], "answer": "B"},
            {"id": 102, "question": "Capital of Vietnam?", "options": ["A. Hanoi", "B. Da Nang", "C. Ho Chi Minh City", "D. Hue"], "answer": "A"},
            {"id": 103, "question": "5 * 6 = ?", "options": ["A. 30", "B. 25", "C. 20", "D. 15"], "answer": "A"},
            {"id": 104, "question": "Color of the sky?", "options": ["A. Blue", "B. Red", "C. Yellow", "D. Black"], "answer": "A"},
        ]

    def get_random_questions(self, n):
        return random.sample(self.questions, n)


# ==================== Result & ResultManager ====================
class Result:
    # THAY ĐỔI: Thêm student_answers để lưu chi tiết bài làm
    def __init__(self, student_name, score, total, student_answers):
        self.student_name = student_name
        self.score = score
        self.total = total
        self.student_answers = student_answers

    def __str__(self):
        detail = "\n    Answers:\n"
        for q_id, ans in self.student_answers.items():
            detail += f"    - Question ID {q_id}: Answered {ans['user_answer']} (Correct: {ans['correct_answer']}) - {('Correct' if ans['is_correct'] else 'Wrong')}\n"
        
        return f"Student: {self.student_name} | Score: {self.score}/{self.total} {detail}"


class ResultManager:
    def __init__(self):
        self.results = []

    def add_result(self, result):
        self.results.append(result)

    def show_all_results(self):
        print("\n=== All Exam Results ===")
        for r in self.results:
            print(r)


# ========================== Exam ===========================
class Exam:
    def __init__(self, student_name, questions, duration_seconds=30):
        self.student_name = student_name
        self.questions = questions
        self.duration = duration_seconds
        self.correct_count = 0
        self.time_left = duration_seconds
        self.exam_over = False
        self.lock = threading.Lock() 
        # BỔ SUNG: Khởi tạo Dictionary để lưu câu trả lời chi tiết
        # Format: {question_id: {'user_answer': 'X', 'correct_answer': 'Y', 'is_correct': True/False}}
        self.student_answers = {} 

    def countdown_timer(self):
        import sys 

        while True:
            with self.lock:
                if self.exam_over or self.time_left <= 0:
                    break
                
                sys.stdout.write(f"\rTime left: {self.time_left:02d} sec") 
                sys.stdout.flush()

                self.time_left -= 1
            
            time.sleep(1)

        with self.lock:
            if not self.exam_over:
                print("\nTime is up! Auto submitting the exam.")
                self.exam_over = True

    def get_input_with_timeout(self, prompt, timeout):
        q = queue.Queue()

        def temp_input():
            try:
                ans = input(prompt)
                q.put(ans)
            except EOFError:
                q.put(None)

        t = threading.Thread(target=temp_input)
        t.daemon = True
        t.start()

        while True:
            with self.lock:
                is_over = self.exam_over
                
            if is_over:
                return None
            
            try:
                ans = q.get(timeout=0.1) 
                return ans 
            except queue.Empty:
                pass
            
            with self.lock:
                if self.time_left <= 0:
                    return None
            

    def start_exam(self):
        print(f"\n=== Starting Exam for {self.student_name} ===")
        print(f"Time allowed: {self.duration} seconds\n")

        timer_thread = threading.Thread(target=self.countdown_timer)
        timer_thread.start()

        for i, q in enumerate(self.questions, start=1):
            
            with self.lock:
                if self.exam_over:
                    break

            print(f"\nQuestion {i} (ID: {q['id']}): {q['question']}")
            for opt in q["options"]:
                print(opt)

            with self.lock:
                current_time_left = self.time_left

            ans = self.get_input_with_timeout("Your answer: ", timeout=current_time_left)

            # --- LƯU BÀI LÀM (SUBMIT ANSWER) ---
            user_input = ans if ans is not None else ""
            user_answer = user_input.strip().upper()
            is_correct = False
            
            if user_answer == q["answer"]:
                is_correct = True
                self.correct_count += 1

            # Lưu chi tiết câu trả lời vào student_answers
            self.student_answers[q['id']] = {
                'user_answer': user_answer,
                'correct_answer': q['answer'],
                'is_correct': is_correct,
            }
            # ---------------------------------------------

            if ans is None: 
                print("No answer (timeout/exam over).")
                break

        with self.lock:
            self.exam_over = True
            
        timer_thread.join()

        score = self.correct_count
        total = len(self.questions)

        print("\n==============================")
        print(f"Your Score: {score}/{total}")
        print("==============================\n")
        
        # Truyền chi tiết bài làm vào Result
        return Result(self.student_name, score, total, self.student_answers)

# ==================== ExamManager ====================
class ExamManager:
    def __init__(self, question_bank):
        self.question_bank = question_bank
        self.result_manager = ResultManager()

    def conduct_exam(self, student_name):
        questions = self.question_bank.get_random_questions(3)
        exam = Exam(student_name, questions, duration_seconds=30)
        result = exam.start_exam()
        self.result_manager.add_result(result)

    def show_all_results(self):
        self.result_manager.show_all_results()


# ==================== Main ====================
if __name__ == "__main__":
    bank = QuestionBank()
    manager = ExamManager(bank)

    name = input("Enter student name: ")
    manager.conduct_exam(name)
    manager.show_all_results()

