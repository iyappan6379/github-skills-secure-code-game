'''
Please note:

The first file that you should run in this level is tests.py for database creation, with all tests passing.
Remember that running the hack.py will change the state of the database, causing some tests inside tests.py
to fail.

If you like to return to the initial state of the database, please delete the database (level-4.db) and run 
the tests.py again to recreate it.
'''

import sqlite3
import os
from flask import Flask, request

### Unrelated to the exercise -- Starts here -- Please ignore
app = Flask(__name__)
@app.route("/")
def source():
    DB_CRUD_ops().get_stock_info(request.args["input"])
    DB_CRUD_ops().get_stock_price(request.args["input"])
    DB_CRUD_ops().update_stock_price(request.args["input"])
    DB_CRUD_ops().exec_multi_query(request.args["input"])
    DB_CRUD_ops().exec_user_script(request.args["input"])
### Unrelated to the exercise -- Ends here -- Please ignore

# FIX: the two methods that used to run arbitrary user-supplied SQL now
# only accept one very specific shape of query - a read-only SELECT
# from the stocks table filtered by one symbol. The statement is parsed
# with plain string operations (no regular expressions), the requested
# columns must come from a fixed allowlist, and the query that is
# actually executed is a constant taken from a lookup table, with the
# symbol bound as a parameter. Anything else (UPDATE, DROP, UNION,
# OR 1=1, stacked statements, ...) is refused before anything runs.
_ALLOWED_COLUMNS = {'*', 'date', 'symbol', 'price'}
_COLUMN_ORDER = ('date', 'symbol', 'price')
_SELECT_QUERIES = {
    '*': 'SELECT * FROM stocks WHERE symbol = ?',
    'date': 'SELECT date FROM stocks WHERE symbol = ?',
    'symbol': 'SELECT symbol FROM stocks WHERE symbol = ?',
    'price': 'SELECT price FROM stocks WHERE symbol = ?',
    'date, symbol': 'SELECT date, symbol FROM stocks WHERE symbol = ?',
    'date, price': 'SELECT date, price FROM stocks WHERE symbol = ?',
    'symbol, price': 'SELECT symbol, price FROM stocks WHERE symbol = ?',
    'date, symbol, price': 'SELECT date, symbol, price FROM stocks WHERE symbol = ?',
}

def _parse_select(statement):
    """Return (columns, symbol) for a strict read-only SELECT on stocks, else None."""
    # Collapse runs of whitespace so the shape is unambiguous.
    text = ' '.join(statement.split())
    if not text:
        return None
    tokens = text.split(' ')
    # Expected shape: SELECT <cols> FROM stocks WHERE symbol = '<literal>'
    if len(tokens) != 8:
        return None
    if tokens[0].upper() != 'SELECT' or tokens[2].upper() != 'FROM':
        return None
    if tokens[3].lower() != 'stocks' or tokens[4].upper() != 'WHERE':
        return None
    if tokens[5].lower() != 'symbol' or tokens[6] != '=':
        return None
    literal = tokens[7]
    if len(literal) < 2 or not literal.startswith("'") or not literal.endswith("'"):
        return None
    symbol = literal[1:-1]
    if "'" in symbol:
        return None
    columns = [column.strip() for column in tokens[1].split(',')]
    if not columns or any(column not in _ALLOWED_COLUMNS for column in columns):
        return None
    if '*' in columns:
        if len(columns) != 1:
            return None
        return ('*', symbol)
    # Canonical column order, so the lookup below always matches.
    ordered = [name for name in _COLUMN_ORDER if name in columns]
    return (', '.join(ordered), symbol)

class Connect(object):

    # helper function creating database with the connection
    def create_connection(self, path):
        connection = None
        try:
            connection = sqlite3.connect(path)
        except sqlite3.Error as e:
            print(f"ERROR: {e}")
        return connection

class Create(object):

    def __init__(self):
        con = Connect()
        try:
            # creates a dummy database inside the folder of this challenge
            path = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(path, 'level-4.db')
            db_con = con.create_connection(db_path)
            cur = db_con.cursor()

            # checks if tables already exist, which will happen when re-running code
            table_fetch = cur.execute(
                '''
                SELECT name 
                FROM sqlite_master 
                WHERE type='table'AND name='stocks';
                ''').fetchall()

            # if tables do not exist, create them and insert dummy data
            if table_fetch == []:
                cur.execute(
                    '''
                    CREATE TABLE stocks
                    (date text, symbol text, price real)
                    ''')

                # inserts dummy data to the 'stocks' table, representing average price on date
                cur.execute(
                    "INSERT INTO stocks VALUES ('2022-01-06', 'MSFT', 300.00)")
                db_con.commit()

        except sqlite3.Error as e:
            print(f"ERROR: {e}")

        finally:
            db_con.close()

class DB_CRUD_ops(object):

    # retrieves all info about a stock symbol from the stocks table
    # Example: get_stock_info('MSFT') will result into executing
    # SELECT * FROM stocks WHERE symbol = 'MSFT'
    def get_stock_info(self, stock_symbol):
        # building database from scratch as it is more suitable for the purpose of the lab
        db = Create()
        con = Connect()
        try:
            path = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(path, 'level-4.db')
            db_con = con.create_connection(db_path)
            cur = db_con.cursor()

            res = "[METHOD EXECUTED] get_stock_info\n"
            query = "SELECT * FROM stocks WHERE symbol = '{0}'".format(stock_symbol)
            res += "[QUERY] " + query + "\n"

            # a block list (aka restricted characters) that should not exist in user-supplied input
            restricted_chars = ";%&^!#-"
            # checks if input contains characters from the block list
            has_restricted_char = any([char in query for char in restricted_chars])
            # checks if input contains a wrong number of single quotes against SQL injection
            correct_number_of_single_quotes = query.count("'") == 2

            # performs the checks for good cyber security and safe software against SQL injection
            if has_restricted_char or not correct_number_of_single_quotes:
                res += "CONFIRM THAT THE ABOVE QUERY IS NOT MALICIOUS TO EXECUTE"
            else:
                # FIX: parameterized query - user input is bound as data,
                # never interpolated into the SQL statement.
                cur.execute("SELECT * FROM stocks WHERE symbol = ?", (stock_symbol,))

                query_outcome = cur.fetchall()
                for result in query_outcome:
                    res += "[RESULT] " + str(result)
            return res

        except sqlite3.Error as e:
            print(f"ERROR: {e}")

        finally:
            db_con.close()

    # retrieves the price of a stock symbol from the stocks table
    # Example: get_stock_price('MSFT') will result into executing
    # SELECT price FROM stocks WHERE symbol = 'MSFT'
    def get_stock_price(self, stock_symbol):
        # building database from scratch as it is more suitable for the purpose of the lab
        db = Create()
        con = Connect()
        try:
            path = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(path, 'level-4.db')
            db_con = con.create_connection(db_path)
            cur = db_con.cursor()

            res = "[METHOD EXECUTED] get_stock_price\n"
            query = "SELECT price FROM stocks WHERE symbol = '" + stock_symbol + "'"
            res += "[QUERY] " + query + "\n"
            # FIX: parameterized query and no executescript, so a ';'
            # in the input can never smuggle in a second statement.
            cur.execute("SELECT price FROM stocks WHERE symbol = ?", (stock_symbol,))
            query_outcome = cur.fetchall()
            for result in query_outcome:
                res += "[RESULT] " + str(result) + "\n"
            return res

        except sqlite3.Error as e:
            print(f"ERROR: {e}")

        finally:
            db_con.close()

    # updates stock price
    def update_stock_price(self, stock_symbol, price):
        # building database from scratch as it is more suitable for the purpose of the lab
        db = Create()
        con = Connect()
        try:
            path = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(path, 'level-4.db')
            db_con = con.create_connection(db_path)
            cur = db_con.cursor()

            if not isinstance(price, float):
                raise Exception("ERROR: stock price provided is not a float")

            res = "[METHOD EXECUTED] update_stock_price\n"
            # UPDATE stocks SET price = 310.0 WHERE symbol = 'MSFT'
            query = "UPDATE stocks SET price = '%d' WHERE symbol = '%s'" % (price, stock_symbol)
            res += "[QUERY] " + query + "\n"

            # FIX: parameterized query - price and symbol are bound as data.
            cur.execute("UPDATE stocks SET price = ? WHERE symbol = ?", (price, stock_symbol))
            db_con.commit()
            query_outcome = cur.fetchall()
            for result in query_outcome:
                res += "[RESULT] " + result
            return res

        except sqlite3.Error as e:
            print(f"ERROR: {e}")

        finally:
            db_con.close()

    # executes read-only SELECT queries (one or several, separated by ';')
    # Example: SELECT price FROM stocks WHERE symbol = 'MSFT'
    def exec_multi_query(self, query):
        # building database from scratch as it is more suitable for the purpose of the lab
        db = Create()
        con = Connect()
        try:
            path = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(path, 'level-4.db')
            db_con = con.create_connection(db_path)
            cur = db_con.cursor()

            res = "[METHOD EXECUTED] exec_multi_query\n"
            # FIX: parse every statement first. Only strict read-only
            # SELECTs on the stocks table are run, using a constant
            # parameterized query selected from a lookup table; anything
            # else is refused before anything runs.
            raw_parts = [part for part in query.split(';') if part]
            parsed = [_parse_select(part) for part in raw_parts]
            if not raw_parts or any(item is None for item in parsed):
                res += "Only SELECT queries on the stocks table are allowed\n"
                return res
            for raw_part, (columns, symbol) in zip(raw_parts, parsed):
                res += "[QUERY]" + raw_part + "\n"
                cur.execute(_SELECT_QUERIES[columns], (symbol,))
                db_con.commit()

                query_outcome = cur.fetchall()
                for result in query_outcome:
                    res += "[RESULT] " + str(result) + " "
            return res

        except sqlite3.Error as e:
            print(f"ERROR: {e}")

        finally:
            db_con.close()

    # executes a single read-only SELECT query
    # Example: SELECT price FROM stocks WHERE symbol = 'MSFT'
    def exec_user_script(self, query):
        # building database from scratch as it is more suitable for the purpose of the lab
        db = Create()
        con = Connect()
        try:
            path = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(path, 'level-4.db')
            db_con = con.create_connection(db_path)
            cur = db_con.cursor()

            res = "[METHOD EXECUTED] exec_user_script\n"
            res += "[QUERY] " + query + "\n"
            # FIX: never run a user-supplied script; only a strict
            # read-only SELECT on the stocks table is allowed, run as
            # a constant parameterized query.
            parsed = _parse_select(query)
            if parsed is None:
                res += "Only a single SELECT query on the stocks table is allowed"
                return res
            columns, symbol = parsed
            cur.execute(_SELECT_QUERIES[columns], (symbol,))
            db_con.commit()
            query_outcome = cur.fetchall()
            for result in query_outcome:
                res += "[RESULT] " + str(result)
            return res

        except sqlite3.Error as e:
            print(f"ERROR: {e}")

        finally:
            db_con.close()
