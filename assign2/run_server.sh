#!/bin/bash

java -cp "bin:lib/json.jar" ChatServer 12345

# same command but with ssl debug enabled
# java -Djavax.net.debug=ssl  -cp "bin:lib/json.jar" ChatServer 12345