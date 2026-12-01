"""Study guide: L04 Component-based and web-based distributed systems (containers, web services, REST)."""
from excal import Scene, GRAY, RED

GUIDE = {
    "topic": "components-web",
    "summary": "Component-based middleware fixes problems of distributed object middleware by placing components in a container that handles transactions, security, persistence and life cycle for them. Web-based systems instead pass documents over HTTP: SOAP and WSDL web services, and lightweight RESTful services that name resources with URIs.",
    "sections": [
        {
            "title": "Software components",
            "text": "A component is a unit of composition with contractually specified interfaces and explicit dependencies (Szyperski). It has provided methods, required methods, events and properties, and larger systems are built by composing components instead of by inheritance. A component platform rests on three design concepts: a component model, a connection model (method-based or event-based connectors) and a deployment model.",
            "points": ["The binding of provided and required interfaces follows the direction of method calls, not of data flow.",
                       "A contract covers provided and required interfaces, pre- and postconditions, and extra-functional requirements such as transactions, security and performance.",
                       "Compared with objects, components are loosely coupled, give high-level reuse and are a packaging and distribution technology.",
                       "Distributed component technologies: EJB (Sun/Oracle), CORBA Component Model (OMG) and DCOM (Microsoft)."],
            "scene": None,
            "steps": [],
        },
        {
            "title": "Containers: implicit middleware",
            "text": "With distributed object middleware such as CORBA or Java RMI, the object's own code calls the security, transaction and database APIs (explicit middleware). This causes four issues: implicit dependencies, low-level interaction with the middleware, no separation of distributed concerns, and no support for deployment. A container, provided by an application server, intercepts incoming calls and applies these services itself, so the component holds only business logic.",
            "points": ["Container duties: life cycle management, system services such as transactions, security, dynamic deployment and activation, and interception of incoming invocations.",
                       "EJB container-managed transactions use annotations such as @TransactionAttribute(REQUIRED); bean-managed ones call ut.begin() and ut.commit() in the code.",
                       "Middleware services can be changed without changing the application code."],
            "scene": "L04-container",
            "steps": [
                "The client calls makeOrder(), and the call arrives at the container instead of going straight to the component.",
                "The container's interceptor applies the services the component needs, such as security and transactions, through their APIs.",
                "The interceptor passes the call on to the component, which runs nothing but its business logic.",
                "The result goes back to the client through the container, and the component never called a middleware API itself.",
            ],
        },
        {
            "title": "Web services: WSDL, SOAP and UDDI",
            "text": "Web-based systems are document oriented: HTTP is a simple, stateless request-reply protocol that passes documents (HTML, XML, JSON) named by URIs, with no object instantiation, activation or garbage collection. A web service describes its interface in WSDL (abstract part: types, messages, interface; concrete part: binding and service endpoint) and exchanges SOAP messages, XML envelopes with a header and a body, usually carried over HTTP.",
            "points": ["A URL is a URI that includes the resource's location; a URN is a location-independent name that needs a directory lookup.",
                       "Drawbacks of SOAP and WSDL: complex (tools are needed to build a client), heavy XML on the wire and complicated security.",
                       "Unlike CORBA, web services use simple URIs instead of remote object references and have a global scope."],
            "scene": "L04-web-services",
            "steps": [
                "The server publishes its service description, written in WSDL, in the UDDI directory service.",
                "The client looks up the service in the directory and gets the WSDL description.",
                "Stubs for both the client and the server are generated from the WSDL description.",
                "The client calls its stub, which sends a SOAP envelope inside an HTTP POST to the service's endpoint address.",
                "The server stub unpacks the SOAP body, calls the server application and sends back a SOAP response.",
            ],
        },
        {
            "title": "RESTful web services",
            "text": "REST is a lightweight architecture style: every resource is named by a URI and handled with a small, fixed set of HTTP operations (GET, POST, PUT, DELETE). Communication is stateless, client-server and cacheable, and content types come from a constrained set such as JSON, XML, HTML or plain text.",
            "points": ["The action belongs in the HTTP method, not in the URL: DELETE /users/delete breaks REST, DELETE /users/<name> follows it.",
                       "Whether a service uses JSON or XML does not decide whether it is RESTful.",
                       "HTTPS can be used for security."],
            "scene": "L04-rest",
            "steps": [
                "GET on the URI /hr/employee/1428 reads that employee, and the server returns its state as JSON with 200 OK.",
                "POST to /hr/employee adds a new employee resource, and the server answers 201 Created.",
                "PUT on /hr/employee/1428 sends a new representation that replaces the employee's state.",
                "DELETE on /hr/employee/1428 removes the resource, and the server answers 200 OK, as in the lecture example.",
                "Every request carries all it needs, because the server keeps no client session state between requests.",
            ],
        },
    ],
    "remember": [
        "Four issues with object middleware: implicit dependencies, low-level interaction with the middleware, no separation of distributed concerns, no deployment support.",
        "The container in an application server intercepts calls (implicit middleware); an object calling the service APIs itself is explicit middleware.",
        "WSDL describes the service, SOAP carries the messages, UDDI is the directory where services are published and looked up.",
        "A URN is location independent but needs a directory service; a URL contains the location.",
        "A REST URL names a resource: an action such as /users/delete in the URL violates REST (sample exam question 6).",
    ],
}


def scenes():
    out = {}

    # Container intercepting a call (implicit middleware)
    s = Scene()
    s.box(10, 200, 130, 56, "client", "blue")
    s.box(270, 30, 480, 330, dashed=True, container=True)
    s.text(510, 40, "container (application server)", 16, GRAY)
    s.box(295, 90, 160, 56, "component", "green", fs=18)
    s.box(295, 200, 160, 56, "interceptor", "violet", fs=18)
    s.box(575, 110, 160, 46, "security", fs=17)
    s.box(575, 205, 160, 46, "transactions", fs=17)
    s.box(575, 300, 160, 46, "persistence", fs=17)
    s.arrow(142, 215, 293, 215, "1 call", step=1)
    for y in (133, 228, 323): s.arrow(457, 228, 573, y, step=2)
    s.text(495, 140, "2 APIs", 16, step=2)
    s.arrow(375, 198, 375, 148, "3 call", lx=-50, ly=-10, step=3)
    s.arrow(293, 242, 142, 242, "4 result", ly=6, dashed=True, step=4)
    out["L04-container"] = s

    # Web services: publish, look up, generate stubs, SOAP over HTTP
    s = Scene()
    s.box(10, 10, 290, 210, dashed=True, container=True); s.text(155, 20, "client machine", 16, GRAY)
    s.box(460, 10, 290, 210, dashed=True, container=True); s.text(605, 20, "server machine", 16, GRAY)
    s.box(40, 50, 230, 50, "client application", "yellow", fs=18)
    s.box(490, 50, 230, 50, "server application", "yellow", fs=18)
    s.box(40, 140, 230, 50, "stub (from WSDL)", "violet", fs=18, step=3)
    s.box(490, 140, 230, 50, "stub (from WSDL)", "violet", fs=18, step=3)
    s.box(230, 290, 300, 56, "service description (WSDL)", "green", fs=17)
    s.text(380, 352, "directory service (UDDI)", 16, GRAY)
    s.arrow(600, 222, 534, 300, "1 publish", lx=78, ly=-24, step=1)
    s.arrow(228, 300, 160, 222, "2 look up", lx=-78, ly=-24, both=True, step=2)
    s.arrow(272, 155, 488, 155, "4 SOAP request", step=4)
    s.arrow(488, 178, 272, 178, "5 SOAP response", fs=15, ly=6, dashed=True, step=5)
    out["L04-web-services"] = s

    # REST: resources named by URIs, uniform interface
    s = Scene()
    s.box(10, 40, 120, 300, "client", "blue")
    s.box(610, 40, 140, 300, "employee\nresources", "green", fs=18)
    rows = [("1 GET /hr/employee/1428", "200 OK + JSON"), ("2 POST /hr/employee", "201 Created"),
            ("3 PUT /hr/employee/1428", "200 OK"), ("4 DELETE /hr/employee/1428", "200 OK")]
    for k, (req, resp) in enumerate(rows):
        y = 60 + 78 * k
        s.arrow(132, y, 608, y, req, step=k + 1)
        s.arrow(608, y + 22, 132, y + 22, resp, ly=2, dashed=True, step=k + 1)
    s.text(380, 352, "5 stateless: no session state kept on the server", 15, RED, step=5)
    out["L04-rest"] = s
    return out
