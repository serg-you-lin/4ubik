# Definizione delle rotazioni necessarie per la visualizzazione del cubo
# Per ogni faccia di visualizzazione, definisce la rotazione necessaria
# per ogni faccia del cubo (in gradi)
DISPLAY_ROTATIONS = {
    'Front': {
        'Up': 0, 'Down': 0, 'Left': 0, 'Right': 0, 'Front': 0, 'Back': 0
    },
    'Back': {
        'Up': 0, 'Down': 0, 'Left': 180, 'Right': 180, 'Front': 0, 'Back': 0
    },
    'Up': {
        'Up': 0, 'Down': 0, 'Left': 90, 'Right': 270, 'Front': 0, 'Back': 0
    },
    'Down': {
        'Up': 0, 'Down': 0, 'Left': 270, 'Right': 90, 'Front': 0, 'Back': 0
    },
    'Left': {
        'Up': 270, 'Down': 90, 'Left': 0, 'Right': 180, 'Front': 0, 'Back': 180
    },
    'Right': {
        'Up': 90, 'Down': 270, 'Left': 180, 'Right': 0, 'Front': 0, 'Back': 180
    }
}

# Definizione dell'ordine di visualizzazione per ogni faccia di riferimento
# Per ogni faccia di visualizzazione, definisce l'ordine delle facce
# da mostrare nel layout della console
DISPLAY_LAYOUT = {
    'Front': {
        'over': 'Back',
        'top': 'Up',
        'middle': ['Left', 'Front', 'Right'],
        'bottom': 'Down'
    },
    'Back': {
        'over': 'Front',
        'top': 'Down',
        'middle': ['Left', 'Back', 'Right'],
        'bottom': 'Up'
    },
    'Up': {
        'over': 'Down',
        'top': 'Back',
        'middle': ['Left', 'Up', 'Right'],
        'bottom': 'Front'
    },
    'Down': {
        'over': 'Up',
        'top': 'Front',
        'middle': ['Left', 'Down', 'Right'],
        'bottom': 'Back'
    },
    'Left': {
        'over': 'Right',
        'top': 'Up',
        'middle': ['Back', 'Left', 'Front'],
        'bottom': 'Down'
    },
    'Right': {
        'over': 'Left',
        'top': 'Up',
        'middle': ['Front', 'Right', 'Back'],
        'bottom': 'Down'
    }
}