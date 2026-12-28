"""Things the regular checks can't infer from a view over the roof."""
import numpy as np
HIDDEN={
    'skid':'Just the slipping heels at the cornice.',
    'twelve':'Down past the boots to the parked car.',
    'look':'Gus asks Marv to look straight down. Cut on land.',
    'align':'The comparison frame before the cutaway to the dial.',
    'clear':'The same boots just clear of the coupe.',
    'rattle':'Detail of handle and padlock.',
    'fingers':'Insert on the clasped wrist.'
}

def floor(k,f,xyz):
    # Each vertex above the coping has the roof under it. Beyond that, twelve storeys of air.
    return np.where(xyz[:,2]<=0.,0.,-36.)
