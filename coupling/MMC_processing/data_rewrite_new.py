#!anaconda/2-Python2.7.16-new-wxl/bin/python

# This script reads in the data files created by OpenFOAM's sample patch
# function object and creates an updated file that works with the
# timeVaryingFixedMapped boundary condition.
#
# Usage:  ./data_rewrite.py [oldDataFileName] [newDataFileName]  




# User input
import sys
import random
import math

print 'sys = ',sys.argv

oldFile = sys.argv[1]
oldFile1 = sys.argv[2]
newFile = sys.argv[3]
 


fid1 = open(oldFile1,'r')
nDataOld1 = '\n'
while nDataOld1 == '\n':
    nDataOld1 = fid1.readline()
    
nDataOld1 = int(nDataOld1)

k = []
fid1.readline()
for i in range(nDataOld1):
    data1 = fid1.readline()
    data1 = data1.lstrip(' ')
    data1 = data1.rstrip('\n')
    data1 = data1.split()

    #k_flux=random.uniform(-1, 1) 
    kk=float(data1[0])
    #kk0=k_flux
    k.append(kk)
       #kk0.append(kk0)
# Close the data file.
fid1.close()

# Open the data file output by the sample patch function object.
fid = open(oldFile,'r')
# Find the number of data points.
nDataOld = '\n'
while nDataOld == '\n':
    nDataOld = fid.readline()
    
nDataOld = int(nDataOld)

# Read in data as text.
Ux = []
Uy = []
Uz = []
dataOld=[]
fid.readline()
for i in range(nDataOld):
    data = fid.readline()
    data = data.lstrip('(')
    data = data.rstrip(')\n')
    data = data.split()
    data00=float(data[0])
    data01=float(data[1])
    data02=float(data[2])

    k_flux=random.uniform(-1, 1)
    if k[i] > 0:
        k[i]=k[i]
    else:
        k[i]=-k[i]
    Ux=data00+k_flux*2*math.sqrt(2*k[i]/1.89)
    Uy=data01+k_flux*2*0.8*math.sqrt(2*k[i]/1.89)
    Uz=data02+k_flux*2*0.5*math.sqrt(2*k[i]/1.89)
    #Ux.append(data00)
    #Uy.append(data01)
    #Uz.append(data02)
    dataOld.append([Ux,Uy,Uz])
# Close the data file.
fid.close()



# Find the size of the data (is it scalar, vector, tensor, symmTensor?)
#dataSize = dataOld[0]
#dataSize = dataSize.lstrip('(')
#dataSize = dataSize.rstrip('\n')
#dataSize = dataSize.rstrip(')')
#dataSize = dataSize.split()
dataSize = 3

# Read in the index file.
#fid = open(indexFile,'r')

# Find the number of indices (or data points that will be kept).
#nDataNew = '\n'
#while nDataNew == '\n':
#    nDataNew = fid.readline()
    
nDataNew = int(nDataOld)

# Read in indices
#indicesNew = []
#fid.readline()
#for i in range(nDataNew):
#    indicesNew.append(int(fid.readline()))
    
# Close the index file
#fid.close()

# Open the new boundary condition data file.
fid = open(newFile,'w')

# Write the header.
if   dataSize == 1:
    dataType = 'scalar'
    average  = '0'
elif dataSize == 3:
    dataType = 'vector'
    average  = '(0 0 0)'
elif dataSize == 6:
    dataType = 'symmTensor'
    average  = '(0 0 0 0 0 0)'
elif dataSize == 9:
    dataType = 'tensor'
    average  = '(0 0 0 0 0 0 0 0 0)'
else:
    print 'Error: Unknown data type\n'
    print 'Need scalar, vector, symmTensor, or tensor'

  

# Write the file header.
fid.write('/*--------------------------------*- C++ -*----------------------------------*\\\n')
fid.write('| =========                 |                                                 |\n')
fid.write('| \\\\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox           |\n')
fid.write('|  \\\\    /   O peration     | Version:  1.6                                   |\n')
fid.write('|   \\\\  /    A nd           | Web:      http://www.OpenFOAM.org               |\n')
fid.write('|    \\\\/     M anipulation  |                                                 |\n')
fid.write('\*---------------------------------------------------------------------------*/\n')
fid.write('FoamFile\n')
fid.write('{\n')
fid.write('    version     2.0;\n')
fid.write('    format      ascii;\n')
fid.write('    class       ')
fid.write(dataType)
fid.write('AverageField;\n')
fid.write('    object      values;\n')
fid.write('}\n')
fid.write('// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //\n\n')
fid.write('// Average\n')
fid.write(average)
fid.write('\n\n\n')

fid.write(str(nDataNew))
fid.write('\n')
fid.write('(\n')
for i in range(nDataNew):
        fid.write('({0} {1} {2})\n'.format(str(dataOld[i][0]),
	                               str(dataOld[i][1]),
				       str(dataOld[i][2])))    
fid.write(')')
fid.close()

# Print information to the screen.
print '\n'
print 'Number of data entries (original) = ', nDataOld
print 'Number of data entries (new) = ', nDataNew
