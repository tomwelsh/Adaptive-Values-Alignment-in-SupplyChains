### Supply Chain Simulation with Adaptive Values Management


import modelSupplychain
import random
import networkx as nx
import matplotlib.pyplot as plt
from multiprocessing.pool import ThreadPool
from statistics import median,mean


class tracingValues:

	def __init__(self):
		self.supplychainSize=100
		self.valuesRange=3
		self.visibilityRange=1
		self.changeFactor=0
		self.valuesQty=1
		self.consumers=[]
		self.attributes=[]
		self.values=[]
		self.threshHold=0

	def genValAttrs(self,attrTemplate,m=0.0,sg=1):
		temp={}
		for k in attrTemplate:
			if len(attrTemplate[k]) > 2:					#if an arbitrary set
				mean = (int(len(attrTemplate[k]))-1)/2
				stdev = len(attrTemplate[k])/6
				try:
					temp[k]=int(random.gauss(mean+m,stdev))
				except Exception as e:
					print(attrTemplate[k])
					print(attrTemplate[k][int(random.gauss(mean+m,stdev))])
					print(e)
					quit()
			elif type(attrTemplate[k][0]) == int:			#if an integer
				temp[k]=int(random.gauss(attrTemplate[k][0]+m,attrTemplate[k][1]))
			elif type(attrTemplate[k][0]) == float:		#if a floating point
				temp[k]=random.gauss(attrTemplate[k][0]+m,attrTemplate[k][1])
			else:							#else should be boolean
				r=random.gauss(m,sg)
				if r <= m:
					temp[k]=False
				else:
					temp[k]=True
		return temp

	def getAttrAssortativity(self,attrTemplate):
		ass={}
		for k in attrTemplate:
			ass[k]=self.supplyChain.assortativity(k)
		return ass

	def assignConsumerAttrs(self,n,attrTemplate,m=0.0):
		for consumer in range(n):
			self.consumers.append(self.attrToVals(self.genValAttrs(attrTemplate,m),attrTemplate))

	def adjustConsumerAttrs(self,attrTemplate,rate,m=0.0):
		for i in range(len(self.consumers)):
			if random.random() > rate:
				self.consumers.pop()
				self.assignConsumerAttrs(1,attrTemplate)

	def assignProducerAttrs(self,actors,attrTemplate,m=0.0):
		for actor in actors:
			temp=self.attrToVals(self.genValAttrs(attrTemplate,m),attrTemplate)
			self.supplyChain.sc.nodes[actor]['conflicts']={}
			for k in temp:
				self.supplyChain.sc.nodes[actor][k]=temp[k]
				self.supplyChain.sc.nodes[actor]['conflicts'][k]=0


	def getProducerAttrs(self,actor,attrTemplate):
		out={}
		for k in attrTemplate:
			out[k]=self.supplyChain.sc.nodes[actor][k]
		return out

	def attrToVals(self,attrs,attrTemplate):
		#convert all values to floats
		#compare distance between value and the mean or lowest if set
		conv={}
		for k in attrTemplate:
			if len(attrTemplate[k]) > 2:					#if an arbitrary set
				# get index in set as float
				# set to index
				index=1/len(attrTemplate[k])
				conv[k]=(attrs[k]*index)
			elif type(attrTemplate[k][0]) == float:		
				conv[k]=attrs[k]-attrTemplate[k][0]
			else:										#else if boolean, set
				conv[k]=attrs[k]
		return(conv)

	def attrComparison(self,attrs1,attrs2,attrTemplate):
		temp={}
		for k in attrs1:
			if len(attrTemplate[k]) > 2:
				temp[k]=attrs1[k]-attrs2[k]
			elif type(attrTemplate[k][0]) == float:
				temp[k]=attrs1[k]-attrs2[k]
			else:
				temp[k]=not(attrs1[k]^attrs2[k])
		return temp

	def attrConflictCheck(self,diff,attrTemplate,scale=1):
		result={}
		for k in attrTemplate:
			if len(attrTemplate[k]) > 2:					#if an arbitrary set
				#if diff is one (index * scaling qty) away then pass else fail  
				index=1/len(attrTemplate[k])
				if abs(diff[k]) <= index:
					if diff[k] < 0:
						result[k]= -1
					elif diff[k] > 0:
						result[k] = 1
				else:
					result[k] = 0

			elif type(attrTemplate[k][0]) == float:			# if a PDF
				#if diff is less than one standard deviation away then :
					#-1 for too low
					#+1 for too high
					#0 for correct
				if abs(diff[k]) <= attrTemplate[k][1]:
					if diff[k] < 0:
						result[k]= -1
					elif diff[k] > 0:
						result[k] = 1
				else:
					result[k] = 0
			else:										#else if boolean, set
				result[k]=int(diff[k])
		return result

	def genSupplyChain(self):
		self.supplyChain=modelSupplychain.supplyChainInterface()
		self.supplyChain.genConnect(self.supplychainSize)
		self.actors=self.supplyChain.sc.nodes

	def consAttrAlignmentCheck(self,vis,attrs,attrTemplate,tolerance=0.75):
		#iterate through each node upto visibility maximum
		#check the consumer's attributes against each producer
		#increment the producers conflicts
		#return a list of conflicts according to a threshold
		conflicts=[]
		for i in range(vis):
			conf=0
			prodAttrs=self.getProducerAttrs(self.plan[i][0],attrTemplate)
			diff=self.attrComparison(attrs,prodAttrs,attrTemplate)
			check = self.attrConflictCheck(diff,attrTemplate)
			for k in check:
				self.supplyChain.sc.nodes[self.plan[i][0]]['conflicts'][k]+=check[k]
				conf+=abs(check[k])
				#print(conf)
			if conf <= len(attrTemplate)*tolerance:
				conflicts.append(0) # conflicts are below threshold
			else:
				conflicts.append(1) # conflicts are above threshold
				#TODO BREAK

		return conflicts

	def getConsumerConflictSum(self,attrTemplate,vis,tol=0.75):
		#return sum of conflicts below a threshold for all consumers
		conf=0
		for c in self.consumers:
			conf+=sum(self.consAttrAlignmentCheck(vis,c,attrTemplate))
		return cons

	def getProducersConflictSum(self,actor,attrTemplate):
		#return a sum of all conflicts registered at the producer
		s=0
		for k in attrTemplate:
			s+=abs(self.supplyChain.sc.nodes[actor]['conflicts'][k])
		return s

	def adaptAttrsToConflicts(self,attrTemplate,rate=1):
		#producer adapts their attributes according to the conflicts stored
		for actor in self.actors:
			count=0
			for k in self.supplyChain.sc.nodes[actor]['conflicts']:
					# array
				if len(attrTemplate[k]) > 2: 
					index=1/len(attrTemplate[k])
					if self.supplyChain.sc.nodes[actor]['conflicts'][k] > 0:  # if conflicts are positive

						inc=(index*rate)
						self.supplyChain.sc.nodes[actor][k]-=min(inc,1)   # increment number of conflict
					elif self.supplyChain.sc.nodes[actor]['conflicts'][k] < 0:
						dec=(index*rate)
						self.supplyChain.sc.nodes[actor][k]+=max(dec,0)

				# pdf
				elif type(attrTemplate[k][0]) == float: 
					if self.supplyChain.sc.nodes[actor]['conflicts'][k] > 0:  # if conflicts are positive
						self.supplyChain.sc.nodes[actor][k]-=(attrTemplate[k][1])*rate  # increment number of conflicts
					elif self.supplyChain.sc.nodes[actor]['conflicts'][k] < 0:
						self.supplyChain.sc.nodes[actor][k]+=(attrTemplate[k][1])*rate 

				# bool
				else:
					self.supplyChain.sc.nodes[actor][k]=int(not(self.supplyChain.sc.nodes[actor][k]))
				self.supplyChain.sc.nodes[actor]['conflicts'][k]=0

	def adaptProducerAttrsLocal(self,attrTemplate,rate=1):
		for node in self.actors:
			attrs=self.getProducerAttrs(node,attrTemplate)

			for x in self.supplyChain.sc.successors(node): 
				prodAttrs=self.getProducerAttrs(x,attrTemplate) 
				for k in attrs:
					attrs[k]+=prodAttrs[k]

			for x in self.supplyChain.sc.predecessors(node):
				prodAttrs=self.getProducerAttrs(x,attrTemplate) 
				for k in attrs:
					attrs[k]+=prodAttrs[k]

			for k in attrs:
				attrs[k]=attrs[k]/(len(list(self.supplyChain.sc.successors(node)))+len(list(self.supplyChain.sc.predecessors(node))))

			if rate >0:
				for k in attrs:
					if len(attrTemplate[k]) > 2:
						index=1/len(attrTemplate[k])
						if self.supplyChain.sc.nodes[node][k] > attrs[k]:
							self.supplyChain.sc.nodes[node][k] -=min(index*rate,1)
						elif self.supplyChain.sc.nodes[node][k] < attrs[k]:
							self.supplyChain.sc.nodes[node][k] += max(index*rate,0)

					elif type(attrTemplate[k][0]) == float:
						if self.supplyChain.sc.nodes[node][k] > attrs[k]:
							self.supplyChain.sc.nodes[node][k] -=(attrTemplate[k][1])*rate
						elif self.supplyChain.sc.nodes[node][k] < attrs[k]:
							self.supplyChain.sc.nodes[node][k] +=(attrTemplate[k][1])*rate

					else:
						self.supplyChain.sc.nodes[node][k]=int(not(self.supplyChain.sc.nodes[node][k]))
			else:
				for k in attrs:
					self.supplyChain.sc.nodes[node][k]=attrs[k]/(len(list(self.supplyChain.sc.successors(node)))+len(list(self.supplyChain.sc.predecessors(node))))
		
	def genPlan(self,node):
		self.plan=list(nx.edge_dfs(self.supplyChain.sc, node, orientation='reverse'))


	def stepPlanChange(self,attrTemplate,values=True,structure=False):
		# change nodes and update the tracing plan
		for node in self.changes(self.actors,self.changeFactor): #for each changed node
			self.plan = self.plan + list(set(nx.edge_dfs(self.supplyChain.sc,node,orientation='reverse'))-set(self.plan))   #add it and its children to plan
			if values==True:
				self.assignProducerAttrs([node],attrTemplate)
			if structure==True:
				print('Do something')

	def draw(self):
		self.supplyChain.drawGraph(self.supplyChain.sc)



	def changes(self,nodes,rate):
		#return a list of nodes which have changed
		for node in nodes:
			if random.random() < rate: yield node

