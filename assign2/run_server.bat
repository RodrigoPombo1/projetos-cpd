@echo off
java -cp "bin;lib/json.jar" ChatServer 12345

REM To enable SSL debug, uncomment the next line:
REM java -Djavax.net.debug=ssl -cp "bin;lib/json.jar" ChatServer 12345