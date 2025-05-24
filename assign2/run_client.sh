#!/bin/bash

java -Djavax.net.debug=ssl -Djavax.net.ssl.trustStore=src/client.truststore -Djavax.net.ssl.trustStorePassword=changeit -cp "bin:lib/json.jar" ChatClient