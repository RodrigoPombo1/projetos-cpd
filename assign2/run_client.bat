@echo off
java -Djavax.net.ssl.trustStore=src/client.truststore -Djavax.net.ssl.trustStorePassword=changeit -cp "bin;lib/json.jar" ChatClient

REM To enable SSL debug, uncomment the next line:
REM java -Djavax.net.debug=ssl -Djavax.net.ssl.trustStore=src/client.truststore -Djavax.net.ssl.trustStorePassword=changeit -cp "bin;lib/json.jar" ChatClient