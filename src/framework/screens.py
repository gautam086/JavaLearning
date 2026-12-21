"""
Screen field coordinates: field_id -> (row, col, length).

tn3270 is coordinate-based; UFT 'field id' has no native tn3270 equivalent, so
each field id maps to its position on the 80x24 grid. Fill these from the same
ChildObjects / ariq_fields.txt enumeration you used in the Reflection setup
(start row / start column / length).

Leave a value as None until you have the real coordinate - set_field_by_id()
raises a clear error rather than typing into the wrong place.

The field ids below are the ones already in the UFT template (ARMN02 address
entry and ARQN02 read-back).
"""

# ARMN02 - address entry fields (CoETESet in ARMN_SetAddressFields)
ARMN_FIELDS = {
    660:  None,   # HOUSE NUMBER   -> (row, col, length)   TODO
    740:  None,   # HOUSE NAME                              TODO
    820:  None,   # ADDRESS LINE 1                          TODO
    900:  None,   # ADDRESS LINE 2                          TODO
    980:  None,   # ADDRESS LINE 3                          TODO
    1060: None,   # ADDRESS LINE 4                          TODO
    1140: None,   # CITY                                    TODO
    1220: None,   # STATE / PROVINCE                        TODO
    1242: None,   # COUNTY                                  TODO
    1300: None,   # POSTAL CODE                             TODO
    1380: None,   # COUNTRY CODE                            TODO
}

# ARQN02 - address read-back fields (same ids as ARMN02 in the template)
ARQN_READ_FIELDS = {
    660:  None,   # HOUSE NUMBER                            TODO
    740:  None,   # HOUSE NAME                              TODO
    820:  None,   # ADDRESS LINE 1                          TODO
    900:  None,   # ADDRESS LINE 2                          TODO
    980:  None,   # ADDRESS LINE 3                          TODO
    1060: None,   # ADDRESS LINE 4                          TODO
    1140: None,   # CITY                                    TODO
    1220: None,   # STATE / PROVINCE                        TODO
    1242: None,   # COUNTY                                  TODO
    1300: None,   # POSTAL CODE                             TODO
    1380: None,   # COUNTRY CODE                            TODO
}

# ARIQ01 - inquiry key fields (Organization / Account) and the command field
ARIQ_ORG_FIELD = None       # (row, col, length)  TODO - Organization input
ARIQ_ACCOUNT_FIELD = None   # (row, col, length)  TODO - Account input
ARIQ_COMMAND_FIELD = None   # (row, col, length)  TODO - command field (for ASD reset)
ARIQ_STATUS_FIELD = None    # (row, col, length)  TODO - Account Status read-back

# A generic command field used to type the next transaction (ARMN, ASHI, ...)
# on ARQN / ARQB.  TODO - the (row, col) of the transaction/command input.
COMMAND_FIELD = None        # (row, col, length)  TODO
