# coding=utf-8
from database import execute_query
from config import DB_CONFIG

class AuthService:
    
    def login(self, login_str, password_str, is_captcha_solved):
        if not login_str or not password_str:
            return {"success": False, "message": "Поля Логин и Пароль обязательны для заполнения"}

        query = f"SELECT * FROM {DB_CONFIG['database']}.Пользователи WHERE логин = %s"
        result = execute_query(query, (login_str,), fetch=True)
        
        if not result:
            return {"success": False, "message": "Вы ввели неверный логин или пароль. Пожалуйста проверьте ещё раз введенные данные"}

        user = result[0]
        user_id = user['id_пользователя']
        
        if user['заблокирован']:
            return {"success": False, "message": "Вы заблокированы. Обратитесь к администратору"}

        if user['пароль'] != password_str:
            self.handle_failed_attempt(user_id)
            check = execute_query(f"SELECT заблокирован FROM {DB_CONFIG['database']}.Пользователи WHERE id_пользователя = %s", (user_id,), fetch=True)
            if check and check[0]['заблокирован']:
                return {"success": False, "message": "Вы заблокированы. Обратитесь к администратору"}
            return {"success": False, "message": "Вы ввели неверный логин или пароль. Пожалуйста проверьте ещё раз введенные данные"}

        if not is_captcha_solved:
            self.handle_failed_attempt(user_id)   
            check = execute_query(f"SELECT заблокирован FROM {DB_CONFIG['database']}.Пользователи WHERE id_пользователя = %s", (user_id,), fetch=True)
            if check and check[0]['заблокирован']:
                return {"success": False, "message": "Вы заблокированы. Обратитесь к администратору"}
            return {"success": False, "message": "Неверно собрана капча!\nПожалуйста, правильно соберите пазл."}

        self.reset_attempts(user_id)
        return {
            "success": True, 
            "message": "Вы успешно авторизовались", 
            "role": user['роль']
        }

 
    def handle_failed_attempt(self, user_id):
        try:
            query = f"""
                UPDATE {DB_CONFIG['database']}.Пользователи
                SET неудачные_попытки = COALESCE(неудачные_попытки, 0) + 1,
                    дата_последней_попытки = CURRENT_TIMESTAMP
                WHERE id_пользователя = %s
                RETURNING неудачные_попытки
            """
            res = execute_query(query, (user_id,), fetch=True)
            
            if res and res[0]['неудачные_попытки'] >= 3:
                execute_query(
                    f"UPDATE {DB_CONFIG['database']}.Пользователи "
                    f"SET заблокирован = TRUE WHERE id_пользователя = %s",
                    (user_id,)
                )
                print(f"Аккаунт {user_id} заблокирован после 3 неудачных попыток")
        except Exception as e:
            print(f"ОШИБКА handle_failed_attempt: {e}")

    def reset_attempts(self, user_id):
        """Сброс попыток при успехе"""
        execute_query(f"UPDATE {DB_CONFIG['database']}.Пользователи SET неудачные_попытки = 0 WHERE id_пользователя = %s", (user_id,))