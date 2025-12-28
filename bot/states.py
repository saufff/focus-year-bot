from aiogram.fsm.state import State, StatesGroup

class SetupStates(StatesGroup):
    waiting_for_goal = State()
    waiting_for_missions = State()
    waiting_for_habits = State()

class MonthPlanningStates(StatesGroup):
    waiting_for_theme = State()
    waiting_for_categories = State()
    waiting_for_rituals = State()
    waiting_for_curriculum = State()
    waiting_for_books = State()

class TaskStates(StatesGroup):
    waiting_for_title = State()
    waiting_for_date = State()
    waiting_for_category = State()
    waiting_for_priority = State()

class CurriculumStates(StatesGroup):
    waiting_for_subject = State()
    waiting_for_plan = State()
    waiting_for_week_plan = State()