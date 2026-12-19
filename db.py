import psycopg2
import psycopg2.extras

def connect():
  conn = psycopg2.connect(
      ### A la fac
    #   host = '', #A REMPLIR
    #   dbname = '', #A REMPLIR
    #   password = '', #A REMPLIR

      ### A la maison
      dbname = "", #A REMPLIR
      password = "", #A REMPLIR
      
      cursor_factory = psycopg2.extras.NamedTupleCursor
  )

  conn.autocommit = True
  return conn