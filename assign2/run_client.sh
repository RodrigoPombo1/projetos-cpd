#!/bin/bash

java -Djavax.net.ssl.trustStore=src/client.truststore -Djavax.net.ssl.trustStorePassword=changeit -cp "bin:lib/json.jar" ChatClient

# same command but with ssl debug enabled
# java -Djavax.net.debug=ssl -Djavax.net.ssl.trustStore=src/client.truststore -Djavax.net.ssl.trustStorePassword=changeit -cp "bin:lib/json.jar" ChatClient