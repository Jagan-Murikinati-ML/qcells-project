How to access Tesla API

We must connect to Tesla instance with whitelisted IP.

Our IPs for AWS VPN are already registered, so we need to connect the instance through AWS VPN. 

In order to use the Tesla API, you must use your email to sign up for Tesla powerhub and then obtain permission.

Please sign up for Tesla and forward your account to the person in charge below.




The certificate must be set properly.
(We have certificate for each of environment.)

grid service(dev) : tesla-powerhub-access-usdev.crt, tesla-powerhub-access-usdev.key

grid service(stage) : tesla-powerhub-access-usstage.crt, tesla-powerhub-access-usstage.key

grid service(prod) : tesla-powerhub-access-usprod.crt, tesla-powerhub-access-usprod.key

monitoring(dev) : tesla-monitoring-access-usdev.crt, tesla-monitoring-access-usdev.key

monitoring(stage) : tesla-monitoring-access-usstage.crt, tesla-monitoring-access-usstage.key

monitoring(prod) : tesla-monitoring-access-usprod.crt, tesla-monitoring-access-usprod.key

Prohibits the private use of certificates for Stage and Prod.

image-20241227-234109.png
Get token for Grid service dev.

You need to use you account for user_id, and the instance_id must be matched with our relevant instance id.

Request



curl --location 'https://gridlogic-api.sn.tesla.services/v2/asset/tokens' \
--header 'content-type: application/json' \
--data-raw ' {
    "user_id": "myungkyoon.kim@qcells.com", 
    "instance_id": "5b3acbbe-eb9b-429a-8b87-52ab485494c2" 
}'
Response



{
    "meta": {
        "request_id": "dbe9f05cb72934e2307f57895a6a1781,dbe9f05cb72934e2307f57895a6a1781",
        "claims_limits": {},
        "pagination": null
    },
    "data": {
        "token": "eyJraWQiOiJGQzY3RUI1OS04RjVDLTQxMUMtQTFDNi1GQkI5Q0YyNDJCOUQiLCJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJRQ2VsbHMtY2E5ZTI4YjI2ODljNmIwMGUxNzI4MjZmY2I1MDA0NDA1OGJlNjlhNyIsImluc3RhbmNlX2lkcyI6WyI1YjNhY2JiZS1lYjliLTQyOWEtOGI4Ny01MmFiNDg1NDk0YzIiXSwic2NvcGVkX3NpdGVfcmVsYXRpb25zaGlwcyI6W10sImFtciI6WyJzd2stZXh0Il0sInJvbGVzIjpbXSwiaXNzIjoiZW5lcmd5LWF1dGgiLCJ1c2VyX2lkIjoiUUNlbGxzLWNhOWUyOGIyNjg5YzZiMDBlMTcyODI2ZmNiNTAwNDQwNThiZTY5YTciLCJzY29wZWRfaW5zdGFuY2VfcmVsYXRpb25zaGlwcyI6W10sImV4cCI6MTczNTM0MzU1OCwiaWF0IjoxNzM1MzQyOTU4LCJlbWFpbCI6IlFDZWxscy1jYTllMjhiMjY4OWM2YjAwZTE3MjgyNmZjYjUwMDQ0MDU4YmU2OWE3IiwianRpIjoiOGUyOTAyODEtNmNiYy00OGY1LWE1NTEtYzk2MTA4OGVlNGVkIn0.Ytup08SUZlI7KL0HDXJdP4M-cSf_jL-DzwXKCXEe6hS9qfqcG2iSjJvnIqISFvIFqfjKyx_8VGqYNixZdup55KMjjb0_NHGwe6941bW7YCdXL4UuU5jR1nRE2AdepxBbC_xfTpVmBw5EeJIurAkF67gWEYanW7lfjZNHLZ68y0d5XdNIzyh81e4NjQT_pz7evMXhkQFK_HlyYSa7PgJObGKQH_zXlSM0ZxrKIv1ZAJYAs7LVMMIfdaxbb_gO20_zlEzhH8dnkEi6V-yHb7MHgMoEhhclhZZCi2mM695ccBQsPGKf3GSaF98ZBMrJBgSM-PX6koQ6V-SeKkvskfD-jQ"
    },
    "links": null
}
Get token for Monitoring.

You need to use you account for user_id, and the instance_id must be matched with our relevant instance id.

Request



curl --location 'https://gridlogic-api.sn.tesla.services/v2/asset/tokens' \
--header 'Content-Type: application/json' \
--data-raw ' {
    "user_id": "myungkyoon.kim@qcells.com", 
    "instance_id": "4fb2a299-be9f-4596-9128-8b79e77163c7" 
}'
Response



{
    "meta": {
        "request_id": "3b432a5e4dc3f77d89762dd904faaf7b,3b432a5e4dc3f77d89762dd904faaf7b",
        "claims_limits": {},
        "pagination": null
    },
    "data": {
        "token": "eyJraWQiOiJGQzY3RUI1OS04RjVDLTQxMUMtQTFDNi1GQkI5Q0YyNDJCOUQiLCJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJRQ2VsbHMtY2E5ZTI4YjI2ODljNmIwMGUxNzI4MjZmY2I1MDA0NDA1OGJlNjlhNyIsImluc3RhbmNlX2lkcyI6WyI1YjNhY2JiZS1lYjliLTQyOWEtOGI4Ny01MmFiNDg1NDk0YzIiXSwic2NvcGVkX3NpdGVfcmVsYXRpb25zaGlwcyI6W10sImFtciI6WyJzd2stZXh0Il0sInJvbGVzIjpbXSwiaXNzIjoiZW5lcmd5LWF1dGgiLCJ1c2VyX2lkIjoiUUNlbGxzLWNhOWUyOGIyNjg5YzZiMDBlMTcyODI2ZmNiNTAwNDQwNThiZTY5YTciLCJzY29wZWRfaW5zdGFuY2VfcmVsYXRpb25zaGlwcyI6W10sImV4cCI6MTczNTM0Mzc4OCwiaWF0IjoxNzM1MzQzMTg4LCJlbWFpbCI6IlFDZWxscy1jYTllMjhiMjY4OWM2YjAwZTE3MjgyNmZjYjUwMDQ0MDU4YmU2OWE3IiwianRpIjoiOGMwNTdjNDItNGJhZC00MWNkLTgzMWUtNjM3NzEyNjFiMTQ3In0.ww6xu0wZJ4yKH0wCXHej5wa0q4203tgs0Kw-OXDXA5lDKQAsf0Lekm5i35oWmXUwprL-OKnC-7qqFKv3lv4B1vgfNRu9inrOJg2e96wKcHkx1TEdLS5El0n9UjNTqT-UwsoihC7hFMpGo2h762O9rUmJI5g525bjkucYSfr-opzSPMLAnldBPCo2azwFGz3eZe4g1z5_fD7yr6wPSiO98N_JppTmDXsICfmSOUWAFRieJYkOXa_6jrfOPfN_LdBDe8CPmc05bTyvnnJQD3tDDimP8QRiLEWVvHTgq8WB0Q_7NSi7EoEc-VB47ntgGsL8ZeK3_ibOh2MU_XXB_Iuoew"
    },
    "links": null
}
 

Reference : How to get certificate and provide IP Whitelist to Tesla

Provide the IP whitelist

Provide Tesla with the public, static IP addresses of all devices that will be used to access the API.

Email the list of IP addresses to your Tesla account manager for whitelisting. 

Nima에게 전달하여 요청 or 담당자 email 받기

Get your certificate



$ openssl req -sha256 -newkey rsa:2048 -keyout <filename>.key -out <filename>.csr –nodes
After running this command, enter values for:

Country Code (C)

Province, Region, County or State (ST)

Town / City (L)

Common Name (CN)

Organization (O)

Organization Unit (OU)

Leave the challenge password field blank.

If you want each server that accesses the API to have its own unique private key file (recommended), run the OpenSSL command from each device that will be accessing the API and generate distinct CSR files for each device.

Email your CSR, which includes your public key, to Tesla.

Nima에게 전달하여 요청 or 담당자 email 받기

Tesla then sends you a PEM encoded X.509 certificate, which is encrypted using your public key.

Retrieve a token

The token is valid for 10 minutes.

Call Retrieve a token API



curl --key <YourPrivate>.key --cert <YourSigned>.crt -X POST https://gridlogic-api.sn.tesla.services/v2/asset/tokens
 -H 'content-type: application/json'
 -d '{
    "user_id": "email@qcells.com",
    "instance_id": "<INSTANCE_ID>"
 }'
<YourPrivate> becomes the file path of your CSR private key file

<YourSigned> becomes the file path of your signed certificate file

<INSTANCE_ID> becomes your Instance ID 

response



{
    "data":{
        "token": "<JWT_TOKEN>"
    }
}
Access the API

example



curl --key <YourPrivate>.key --cert <YourSigned>.crt 
  -X GET https://gridlogic-api.sn.tesla.services/v2/asset/groups
  -H 'authorization: Bearer <JWT TOKEN>'
Provide Site Information (사이트 설정 이야기) (optional / Qommand에서 호출이 필요할때 설정)

In parallel with the above steps (1) through (4), you can set up access to eligible sites:

Provide Tesla with the serial numbers of the gateways associated with the eligible sites. For industrial sites, provide the DIN of the Tesla Site Controller, which will have the format STST- SM-####.

The Tesla Applications Engineer enrolls those sites in your program.

Retrieve data and send control commands (if applicable) to those enrolled sites.