# Values in Supply Chains - Model and Simulation
#
#
# Supply chain simulation:
# For each loop:
	# Pool of end-consumers will trace for chain and perform values verification
	# Values misalignment will be stored
	# Supply chain actors adapt values
	# Supply chain actors and end-consumer changes
# Record mean of values misalignment and assortativity

from multiprocessing import Pool, cpu_count, Manager
from valuesTrace import tracingValues
from statistics import median,mean
import time



def runTest(index,adaptProducer,adaptConsumer,conflictAdaptRate,localAdaptRate,consumerTolerance=0.75,size=50,customers=100):
	sustAttrTemplate={'energy':[1.0,0.5],'travel':[1.0,0.25],'organic':[False,True],'packaging':[0,1,2],'recycling':[0,1,2]}

	traceVal=tracingValues()
	traceVal.supplychainSize=size
	traceVal.genSupplyChain()
	traceVal.genPlan('0.0')

	
	traceVal.assignProducerAttrs(traceVal.actors,sustAttrTemplate)
	traceVal.assignConsumerAttrs(customers,sustAttrTemplate)
	conflicts=0
	assort=[0]
	
	for i in range(100):
		# monitor supply chain reconfiguration
		assort.append(mean(list(traceVal.getAttrAssortativity(sustAttrTemplate).values())))

		if adaptProducer > 0:
			traceVal.stepPlanChange(sustAttrTemplate,adaptProducer)		#Instigate 
		
		if adaptConsumer > 0:												
			traceVal.adjustConsumerAttrs(sustAttrTemplate,adaptConsumer) #change consumer attributes (doesnt seem to do anything...)


		# analyse conflicts

		for c in traceVal.consumers:
			if sum(traceVal.consAttrAlignmentCheck(size-1,c,sustAttrTemplate,consumerTolerance)) > 0:
				conflicts+=1

		#conflicts+=(traceVal.getConsumerConflictSum(sustAttrTemplate,traceVal.supplychainSize-1))	#calculate the sum of conflcits

		
		# plan and execute new attributes

		if conflictAdaptRate > 0:
			traceVal.adaptAttrsToConflicts(sustAttrTemplate,conflictAdaptRate) #Adapt producer values to conflicts

		if localAdaptRate>0:
			traceVal.adaptProducerAttrsLocal(sustAttrTemplate,localAdaptRate)		 #Adapt producer values to neighbourhood values

		
	print("%f,%f,%f,%f,%f,%f,%f,%f" % (adaptProducer,adaptConsumer,conflictAdaptRate,localAdaptRate,consumerTolerance,conflicts/100/customers,mean(assort),median(assort)))

	return "%f,%f,%f,%f,%f,%f,%f,%f\n" % (adaptProducer,adaptConsumer,conflictAdaptRate,localAdaptRate,consumerTolerance,conflicts/100/customers,mean(assort),median(assort))


if __name__ == "__main__":

	supplychainSize=50
	customers=100
	nWorkers=cpu_count()
	data=open(("SCVlog-cust-%d-size-%d-%f" % (supplychainSize,customers,time.time())),"w")
	data.write("%s,%s,%s,%s,%s,%s,%s,%s,\n" % ("AdaptProducer","AdaptConsumer","AdaptConflictRate","AdaptLocalRate","Tolerance","Conflicts","AssortMean","AssortMed"))
	#thresh=2
	
	conflRate=[0.01,0.1]
	localRate=[0.01,0.1]
	consumerChangeRate=[0,0.5]
	consumerTolerance=[0.0,0.55,0.75,0.9,1]
	adaptLocal=[0,1]
	producerChangeRate=[0.01,0.1]

	total = len(conflRate)*len(localRate)*len(consumerChangeRate)*len(consumerTolerance)*len(producerChangeRate)
	tasks=[]
	j=0
	for i in range(1000):
		for adaptProducer in producerChangeRate:
			for adaptConsumer in consumerChangeRate:
				for conflictAdaptRate in conflRate:
					for localAdaptRate in localRate:
						for tolerance in consumerTolerance:
							output=""
							tasks.append((j,adaptProducer,adaptConsumer,conflictAdaptRate,localAdaptRate,tolerance,supplychainSize,customers))
							j+=1

	with Pool(nWorkers) as pool:
		for result in pool.starmap(runTest,tasks):
			data.write(result)
			
	data.close()
