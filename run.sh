#!/usr/bin/env bash
set -e

source venv/bin/activate

LOG_NAME="log_run.txt"
CORE=2
RANDOM_TG_LOWER_RANGE=1
RANDOM_TG_UPPER_RANGE=21

ENVS=("STRICT")
DEADLINES=("MODERATE")
METHODS=("ILP")

SIZES=(MEDIUM)
METHOD_TYPES=(
#  ITERATIVE_FAILURE
  PRIMARY_BACKUP_TWO_STEPS
#  PRIMARY_BACKUP_ONE_STEP
)

PRS=(DISABLED NODE CORE DVFS)

RANDOM_TG_TYPES=(RANDOM)
RANDOM_TG_SIZES=(MEDIUM)

for ENV in "${ENVS[@]}"; do
for DEADLINE in "${DEADLINES[@]}"; do
for METHOD in "${METHODS[@]}"; do
for SIZE in "${SIZES[@]}"; do
for METHOD_TYPE in "${METHOD_TYPES[@]}"; do

    case "$METHOD_TYPE" in

        ITERATIVE_FAILURE)
            BACKUPS=(0)
            VALID_PRS=(DISABLED NODE CORE DVFS)
            ;;

        PRIMARY_BACKUP_TWO_STEPS)
            BACKUPS=(1)
            VALID_PRS=(NODE CORE DVFS)
            ;;

        PRIMARY_BACKUP_ONE_STEP)
            BACKUPS=(1)
            VALID_PRS=(DISABLED)
            ;;

        PRIMARY_BACKUP_BUDDY_NODE_DEADLINE)
            BACKUPS=(1)
            VALID_PRS=(CORE DVFS)
            ;;

        PRIMARY_BACKUP_BUDDY_NODE_CORE)
            BACKUPS=(1)
            VALID_PRS=(NODE CORE DVFS)
            ;;

    esac


#    for BACKUP in "${BACKUPS[@]}"; do
#    for PR in "${VALID_PRS[@]}"; do
#        echo "Running: $ENV $SIZE $DEADLINE $METHOD $METHOD_TYPE $BACKUP $PR"
#        GRB_LICENSE_FILE=/home/sajkh03/gurobi.lic chrt -f 99 taskset -c $CORE python3 SDE_run.py "$ENV" "$SIZE" "$DEADLINE" "$METHOD" "$METHOD_TYPE" "$BACKUP" "$PR"
#    done
#    done

    for BACKUP in "${BACKUPS[@]}"; do
      for PR in "${VALID_PRS[@]}"; do
          for RANDOM_TG_TYPE in "${RANDOM_TG_TYPES[@]}"; do
            for RANDOM_TG_SIZE in "${RANDOM_TG_SIZES[@]}"; do
              for ((RANDOM_TG_INDEX=$RANDOM_TG_LOWER_RANGE; RANDOM_TG_INDEX<=$RANDOM_TG_UPPER_RANGE; RANDOM_TG_INDEX++)); do
                echo "Started: $(date)" >> $LOG_NAME
                echo "Running: $ENV $SIZE $DEADLINE $METHOD $METHOD_TYPE $BACKUP $PR $RANDOM_TG_TYPE $RANDOM_TG_SIZE $RANDOM_TG_INDEX" >> $LOG_NAME
                GRB_LICENSE_FILE=/home/sajadkh/gurobi.lic chrt -f 99 taskset -c $CORE python3 RD_run.py "$ENV" "$SIZE" "$DEADLINE" "$METHOD" "$METHOD_TYPE" "$BACKUP" "$PR" "$RANDOM_TG_TYPE" "$RANDOM_TG_SIZE" "$RANDOM_TG_INDEX" "$((RANDOM_TG_INDEX + 1))"
                echo "Finished: $(date)" >> $LOG_NAME
              done
            done
          done
      done
    done

done
done
done
done
done