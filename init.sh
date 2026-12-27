#!/bin/bash

SCRIPT=$(readlink -f $0)
SCRIPTPATH=`dirname $SCRIPT`
cd $SCRIPTPATH

source .venv/bin/activate

while true
do
    python3 frame.py >> frame.log 2>&1
    sleep 5
done
