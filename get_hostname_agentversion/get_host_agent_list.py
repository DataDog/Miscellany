#!/usr/bin/python
import requests, json, csv

api_key = '<your API key>'
application_key = '<Your application key>'

# Lists every host that reported in the last 3 hours. The API returns at most
# 1,000 hosts per request, so this pages through the results with start and count:
# https://docs.datadoghq.com/api/latest/hosts/get-all-hosts-for-your-organization/
url = "https://app.datadoghq.com/api/v1/hosts"
headers = {'DD-API-KEY': api_key, 'DD-APPLICATION-KEY': application_key}
PAGE_SIZE = 1000

def list_all_hosts():
	host_list = []
	while True:
		params = {'start': len(host_list), 'count': PAGE_SIZE, 'include_hosts_metadata': 'true'}
		r = requests.get(url, headers=headers, params=params)
		print("status:", r.status_code)
		if r.status_code != 200:
			print("Failed to list hosts:", r.text)
			return None
		page = r.json()
		hosts = page.get("host_list", [])
		host_list.extend(hosts)

		got_every_host = len(host_list) >= page.get("total_matching", 0)
		was_last_page = len(hosts) < PAGE_SIZE
		if got_every_host or was_last_page:
			break
	print("listed %d hosts" % len(host_list))
	return {"host_list": host_list, "total_matching": len(host_list)}

def get_host_agentVersion(data):
	host_agent = agent_version(data)
	with open ("host_agent_all.json",'w') as outfile:
		json.dump(host_agent, outfile)
	print("saved host_agent_all.json")

def agent_version(data):
	host_agent = []
	for hosts in data["host_list"]:
		if "agent_version" in hosts["meta"]:
			
			#if you want to get hosts that have the 5.10.1 version of the agent running on it. 
			#please uncomment L27 & L28 and comment out L29. 

			#if hosts["meta"]["agent_version"] == "5.10.1":
			#	host_agent.append({"host_name": hosts["host_name"],"agent_version": hosts["meta"]["agent_version"]})
			host_agent.append({"host_name": hosts["host_name"],"agent_version": hosts["meta"]["agent_version"]})
	
	print("extract host and agent version")
	return host_agent	

data = list_all_hosts()
if data is not None:
	with open ("JSON_API_permalink.json",'w') as outfile:
		json.dump(data, outfile)
	print("saved JSON_API_permalink.json")
	get_host_agentVersion(data)
